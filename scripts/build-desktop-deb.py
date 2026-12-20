"""Build the NOVA desktop update package using Python's standard library."""
import argparse
import gzip
import io
from pathlib import Path
import re
import tarfile

ROOT = Path(__file__).resolve().parents[1]
CHROOT = ROOT / "config/includes.chroot"


def archive(files):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for name, (data, mode) in sorted(files.items()):
            entry = tarfile.TarInfo("./" + name)
            entry.mode = mode
            entry.size = len(data)
            tar.addfile(entry, io.BytesIO(data))
    return gzip.compress(buf.getvalue(), mtime=0)


def build(version, out):
    if not re.fullmatch(r"[0-9]+\.[0-9]+(?:\.[0-9]+)?", version):
        raise ValueError("Expected a numeric release version")
    files = {}
    for folder in ("usr/local/bin", "usr/local/share", "usr/share/gnome-shell/extensions",
                   "usr/share/themes", "usr/share/applications", "etc/xdg/autostart"):
        for path in (CHROOT / folder).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                name = path.relative_to(CHROOT).as_posix()
                mode = 0o755 if name.startswith("usr/local/bin/") else 0o644
                files[name] = (path.read_bytes(), mode)
    # Keep the package small enough for the NOVA updater.
    if sum(len(data) for data, _ in files.values()) > 64 * 1024 * 1024:
        raise ValueError("Desktop files exceed updater size limit")
    files["usr/lib/os-release"] = ((
        f'PRETTY_NAME="NOVA Linux {version} (Horizon)"\nNAME="NOVA Linux"\n'
        f'VERSION_ID="{version}"\nVERSION="{version} (Horizon)"\n'
        'VERSION_CODENAME=horizon\nID=novalinux\nID_LIKE=debian\nLOGO=nova-logo\n'
    ).encode(), 0o644)
    control = {
        "control": ((f"Package: nova-desktop\nVersion: {version}\nArchitecture: all\n"
                     "Maintainer: NOVA Linux Project <noreply@users.noreply.github.com>\n"
                     "Depends: python3, dconf-cli, zenity\n"
                     "Description: NOVA Linux desktop tools and themes\n").encode(), 0o644),
        "postinst": (b"#!/bin/sh\nset -e\nif command -v dconf >/dev/null; then dconf update; fi\n", 0o755)
    }
    parts = [("debian-binary", b"2.0\n"), ("control.tar.gz", archive(control)),
             ("data.tar.gz", archive(files))]
    result = bytearray(b"!<arch>\n")
    for name, data in parts:
        header = f"{name + '/':<16}{0:<12}{0:<6}{0:<6}{'100644':<8}{len(data):<10}\x60\n".encode("ascii")
        assert len(header) == 60
        result.extend(header + data + (b"\n" if len(data) % 2 else b""))
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"nova-desktop_{version}_all.deb"
    path.write_bytes(result)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="0.3")
    parser.add_argument("--out", type=Path, default=ROOT/"out")
    args = parser.parse_args()
    print(build(args.version, args.out))
