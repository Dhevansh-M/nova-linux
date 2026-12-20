"""Offline build of NOVA 0.2 from one verified 0.1 hybrid ISO.

Only the ordinary data area may grow, into existing zero padding. Never
relocate the boot catalog, GRUB, EFI, GPT or MBR. Fail closed for other ISOs.
"""
import argparse
import hashlib
import mmap
import shutil
from pathlib import Path
from struct import pack, unpack_from
from squash import Squash

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = "0cbbe4481546b6d49ec0afb1e5952d143a0aa2d3b9ec36585b69394baa9fea21"
NAME = "nova-linux-0.3-horizon-amd64.iso"
FS = "live/filesystem.squashfs"
SUMS = "sha256sum.txt"
SECTOR = 2048


def digest(data):
    return hashlib.sha256(data).hexdigest()


def records(image, joliet=True):
    def scan(record, prefix):
        sector, size = unpack_from("<I4xI", image, record+2)
        i = sector*SECTOR
        end = i+size
        while i < end:
            if not image[i]:
                i += SECTOR - i % SECTOR
                continue
            length = image[i+32]
            if length > 1:
                name = image[i+33:i+33+length].decode("utf-16-be" if joliet else "ascii")
                path = prefix+name.removesuffix(";1")
                block, length_file = unpack_from("<I4xI", image, i+2)
                if image[i+25] & 2:
                    yield from scan(i, path+"/")
                else:
                    yield path,(i,block*SECTOR,length_file)
            i += image[i]
    return dict(scan((18 if joliet else 16)*SECTOR+156,""))


def both(x):
    return pack("<I",x)+pack(">I",x)


def changes(s):
    cfg = ROOT/"config/includes.chroot"
    changed = {}
    for path in cfg.rglob("*"):
        if not path.is_file() or path.suffix in (".png",".svg",".pyc") or "__pycache__" in path.parts:
            continue
        key = path.relative_to(cfg).as_posix()
        if not (key.startswith(("etc/apt/sources.list.d/", "usr/local/bin/", "usr/local/share/nova-roots.", "usr/local/share/nova-debian-sources.list", "usr/share/themes/", "usr/share/gnome-shell/",
                               "etc/calamares/branding/", "etc/skel/.config/gtk-", "etc/dconf/db/local.d/"))
                or key in {"etc/apt/sources.list", "etc/polkit-1/rules.d/49-nova-nopasswd.rules", "etc/sudoers.d/99-nova-nopasswd",
                           "etc/calamares/modules/users.conf", "etc/modprobe.d/nova-android.conf",
                           "etc/systemd/system/nova-timezone.service", "usr/share/applications/nova-apps.desktop",
                           "usr/share/applications/nova-update.desktop", "etc/xdg/autostart/nova-update.desktop",
                           "usr/share/applications/nova-browser.desktop", "usr/share/applications/nova-software-sources.desktop",
                           "boot/grub/themes/nova/theme.txt"}):
            continue
        data = path.read_bytes().replace(b"\r\n",b"\n")
        mode = 0o755 if key.startswith("usr/local/bin/") else 0o440 if "sudoers.d/" in key else 0o644
        try:
            if s.read(key) == data:
                continue
        except KeyError:
            pass
        changed[key] = (mode,data)
    key = "usr/lib/os-release"
    changed[key] = (0o644,s.read(key).replace(b"0.1",b"0.3"))
    key = "usr/share/applications/calamares-install-debian.desktop"
    changed[key] = (0o644,s.read(key).replace(b"Exec=calamares-install-debian",b"Exec=/usr/local/bin/nova-install"))
    return changed


def manifest(image, files):
    def body(name):
        _, start, length = files[name]
        return memoryview(image)[start:start+length]
    lines = bytes(body(SUMS)).decode().splitlines()
    return "".join(digest(body(path))+"  ./"+path+"\n"
                   for path in (line.split("  ./",1)[1] for line in lines)).encode()


def verify(original, new, edits):
    old = records(original)
    files = records(new)
    assert files.keys()==old.keys()
    assert original[:16*SECTOR] == new[:16*SECTOR] and original[-32768:] == new[-32768:]
    relocated = {o:n for _,o,n in records(new,False).values()}
    for path,(_,start,size) in files.items():
        assert relocated[start] == size, path
        _,src,length = old[path]
        if path not in (FS,SUMS,"boot/grub/grub.cfg","boot/grub/themes/nova/theme.txt"):
            assert original[src:src+length]==new[start:start+size],path
    _,offset,size = files[FS]
    squash = Squash(memoryview(new)[offset:offset+size])
    for path,(mode,data) in edits.items():
        assert squash.read(path)==data, path
        assert unpack_from("<H",squash.get(path),2)[0]==mode,path
    squash.data.release()
    _,start,length = files[SUMS]
    assert new[start:start+length]==manifest(new,files)
    print("Verified both directory trees, boot data, %d modified filesystem entries and media hashes."%len(edits))


def build(src):
    if not __debug__:
        raise RuntimeError("Run Python without -O to enable all build checks.")
    out = ROOT/"out"
    out.mkdir(exist_ok=True)
    final = out/NAME
    tmp = final.with_suffix(".partial.iso")
    if src.resolve() in [final.resolve(),tmp.resolve()]:
        raise ValueError("Input and output must be different files")
    with src.open("rb") as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as original:
        if digest(original)!=BASE_SHA:
            raise ValueError("Expected the original 0.1 ISO from f7bdbe1")
        files = records(original)
        _,offset,size = files[FS]
        s = Squash(memoryview(original)[offset:offset+size])
        edits = changes(s)
        print(f"Rebuilding filesystem metadata for {len(edits)} changes...",flush=True)
        superblock,tail = s.rebuild(edits)
        newsize = (s.it+len(tail)+4095)//4096*4096
        shift = max(0,newsize-size)
        last = max(p+n for _,p,n in files.values())
        assert last+shift < len(original)-32768 and not any(original[last:last+shift])
        print("Filesystem size",newsize,"bytes, using",shift,"bytes of spare space.",flush=True)
        # Drop the exported view before closing the mapped input.
        s.data.release()
        with tmp.open("xb") as t:
            shutil.copyfileobj(f,t,4*1024*1024)
        with tmp.open("r+b") as t, mmap.mmap(t.fileno(),0) as image:
            if shift:
                image.move(offset+size+shift,offset+size,last-offset-size)
            image[offset:offset+len(superblock)] = superblock
            image[offset+s.it:offset+s.it+len(tail)] = tail
            image[offset+s.it+len(tail):offset+newsize] = bytes(newsize-s.it-len(tail))
            for tree in (files,records(original,False)):
                for rec,start,n in tree.values():
                    if start==offset:
                        image[rec+10:rec+18] = both(newsize)
                    elif start>=offset+size:
                        image[rec+2:rec+10] = both((start+shift)//SECTOR)
            for sector,encoding in [(16,"ascii"),(18,"utf-16-be")]:
                for at,n in [(40,32),(574,128)]:
                    p = sector*SECTOR+at
                    text = image[p:p+n].decode(encoding)
                    image[p:p+n] = text.replace("_0_1","_0_3").replace("0.1","0.3").encode(encoding)
            files = records(image)
            for path in ("boot/grub/grub.cfg","boot/grub/themes/nova/theme.txt"):
                _,p,n = files[path]
                assert b"NOVA Linux 0.1" in image[p:p+n]
                image[p:p+n] = image[p:p+n].replace(b"NOVA Linux 0.1",b"NOVA Linux 0.3")
            _,p,n = files[SUMS]
            image[p:p+n] = manifest(image,files)
            verify(original,image,edits)
            image.flush()
            checksum = digest(image)
    tmp.replace(final)
    final.with_suffix(".iso.sha256").write_text(checksum+"  "+final.name+"\n",encoding="ascii",newline="\n")
    print(checksum,final)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_iso",type=Path)
    build(parser.parse_args().base_iso)
