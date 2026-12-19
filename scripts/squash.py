"""NOVA 0.1 offline delta builder. Reuse data blocks and rebuild SquashFS 4 metadata.

The input is restricted to our known zstd image. No device, mount, chroot or
temporary unpacked filesystem is needed. See scripts/remaster.py for the ISO.
"""
import ctypes as C
from ctypes.util import find_library
from pathlib import Path
import os
from struct import pack, unpack_from, iter_unpack
from functools import lru_cache

Z = C.CDLL(str(Path(os.environ.get("ProgramFiles", "C:/Program Files")) /
               "Git/mingw64/bin/libzstd.dll") if os.name == "nt" else find_library("zstd"))
Z.ZSTD_compress.restype = Z.ZSTD_decompress.restype = C.c_size_t
Z.ZSTD_isError.argtypes = [C.c_size_t]
SUPER = "<5I6H8Q"
INVALID = 0xffffffff


def codec(data, capacity=0):
    buf = C.create_string_buffer(capacity or (len(data) * 2 + 128))
    if capacity:
        size = Z.ZSTD_decompress(buf, len(buf), data, len(data))
    else:
        size = Z.ZSTD_compress(buf, len(buf), data, len(data), 16)
    if Z.ZSTD_isError(size):
        raise ValueError("Bad zstd data")
    return buf.raw[:size]


def block(data):
    out = codec(data)
    if len(out) >= len(data):
        return pack("<H", 0x8000 | len(data)) + data
    return pack("<H", len(out)) + out


class Stream:
    def __init__(self):
        self.packed = bytearray()
        self.tail = bytearray()

    def add(self, data):
        ref = len(self.packed) << 16 | len(self.tail)
        self.tail.extend(data)
        while len(self.tail) >= 8192:
            self.packed.extend(block(bytes(self.tail[:8192])))
            del self.tail[:8192]
        return ref

    def finish(self):
        return self.packed + (block(bytes(self.tail)) if self.tail else b"")


class Squash:
    def __init__(self, data):
        self.data = data
        self.sb = list(unpack_from(SUPER, data))
        (magic, self.count, self.stamp, self.size, self.frags, comp, log,
         flags, self.ids, major, minor, self.root, self.used, self.idt, self.xat,
         self.it, self.dt, self.ft, self.et) = self.sb
        if (magic, comp, major, minor, flags, self.size) != (0x73717368, 6, 4, 0, 192, 131072):
            raise ValueError("Expected the NOVA zstd filesystem")
        self.fragments = self.index(self.ft, self.frags * 16)
        self.refs = [r for r, in iter_unpack("<Q", self.index(self.et, self.count * 8))]
        self.numbers = {r: i+1 for i, r in enumerate(self.refs)}
        self.end = dict(zip(sorted(self.refs), sorted(self.refs)[1:] + [(self.dt-self.it)<<16]))
        self.owners = [n for n, in iter_unpack("<I", self.index(self.idt, self.ids*4))]
        self.zero = self.owners.index(0)

    @lru_cache(maxsize=256)
    def meta(self, pos):
        header, = unpack_from("<H", self.data, pos)
        stop = pos + 2 + (header & 32767)
        v = bytes(self.data[pos+2:stop])
        return (v if header & 32768 else codec(v, 8192)), stop

    def index(self, start, count):
        offsets = unpack_from("<%dQ" % ((count + 8191)//8192), self.data, start)
        buf = b"".join(self.meta(off)[0] for off in offsets)
        assert len(buf) == count
        return buf

    def inode(self, ref):
        stop = self.end[ref]
        pos = self.it + (ref >> 16)
        result = bytearray()
        skip = ref & 65535
        while pos < self.it+(stop >> 16):
            buf, pos = self.meta(pos)
            result.extend(buf[skip:])
            skip = 0
        if stop & 65535:
            result.extend(self.meta(pos)[0][skip:stop & 65535])
        assert unpack_from("<I", result, 12)[0] == self.numbers[ref]
        return bytes(result)

    def children(self, raw):
        kind, = unpack_from("<H", raw)
        if kind == 1:
            start, links, n, off, parent = unpack_from("<IIHHI", raw, 16)
        elif kind == 8:
            links, n, start, parent, _, off = unpack_from("<IIIIHH", raw, 16)
        else:
            raise NotADirectoryError()
        pos = self.dt + start
        buf = bytearray()
        n -= 3
        while len(buf) < n:
            b, pos = self.meta(pos)
            buf.extend(b[off:])
            off = 0
        i = 0
        while i < n:
            count, base, num = unpack_from("<III", buf, i)
            i += 12
            for _ in range(count+1):
                ofs, diff, typ, length = unpack_from("<HhHH", buf, i)
                i += 8
                name = bytes(buf[i:i+length+1])
                i += length + 1
                ref = base << 16 | ofs
                assert self.numbers[ref] == num + diff
                yield name, ref, typ
        assert i == n

    def get(self, path):
        ref = self.root
        for name in path.strip("/").split("/"):
            entries = {s:r for s,r,_ in self.children(self.inode(ref))}
            ref = entries[name.encode()]
        return self.inode(ref)

    def read(self, path):
        raw = self.get(path)
        kind, = unpack_from("<H", raw)
        if kind == 2:
            start, frag, off, size = unpack_from("<4I", raw, 16)
            blk = 32
        elif kind == 9:
            start, size, sparse, links, frag, off, attr = unpack_from("<QQQIIII", raw, 16)
            blk = 56
        else:
            raise ValueError((path,kind))
        def decode(pos, tag):
            b = bytes(self.data[pos:pos+(tag & 0xffffff)])
            return b if tag & 0x1000000 else codec(b, self.size)
        data = bytearray()
        for tag, in iter_unpack("<I",raw[blk:]):
            data.extend(decode(start,tag) if tag else bytes(self.size))
            start += tag & 0xffffff
        if frag != INVALID:
            pos, tag = unpack_from("<QI",self.fragments,frag*16)
            data.extend(decode(pos,tag)[off:off+size%self.size])
        assert len(data) == size
        return bytes(data)

    def rebuild(self, changes):
        """Return the superblock and replacement tail starting at inode_table_start."""
        items = {}
        for path, blob in changes.items():
            folder, _, name = path.strip("/").rpartition("/")
            items.setdefault(folder.encode(), {})[name.encode()] = blob
        inos, dirs = Stream(), Stream()
        lookup = [None] * self.count
        extra = bytearray()
        changed = set()

        def write_file(number, blob):
            mode, body = blob
            raw = pack("<4H6I", 2, mode, self.zero, self.zero, self.stamp, number,
                       self.it + len(extra), INVALID, 0, len(body))
            for start in range(0,len(body),self.size):
                buf = body[start:start+self.size]
                comp = codec(buf)
                if len(comp) < len(buf):
                    extra.extend(comp)
                    raw += pack("<I", len(comp))
                else:
                    extra.extend(buf)
                    raw += pack("<I", 0x1000000 | len(buf))
            return raw

        def walk(ref, path, change=None):
            if ref is None:
                lookup.append(None)
                number = len(lookup)
            else:
                number = self.numbers[ref]
                if lookup[number-1] is not None:
                    assert change is None
                    return lookup[number-1], number
            if change is not None:
                if ref is not None:
                    assert self.inode(ref)[0] in (2,9)
                raw = write_file(number, change)
                changed.add(path)
            else:
                raw = self.inode(ref)
                if raw[0] in (1,8):
                    entries = {s:(r,t) for s,r,t in self.children(raw)}
                    edits = items.get(path,{})
                    for s in edits:
                        entries.setdefault(s,(None,2))
                    data = bytearray()
                    group = []
                    def emit():
                        if not group:
                            return
                        data.extend(pack("<III",len(group)-1,group[0][0]>>16,group[0][1]))
                        for address, no, typ, name in group:
                            data.extend(pack("<HhHH", address & 65535, no-group[0][1], typ, len(name)-1))
                            data.extend(name)
                        group.clear()
                    for name, (child, typ) in sorted(entries.items()):
                        sub = path+b"/"+name if path else name
                        addr, no = walk(child,sub,edits.get(name))
                        if group and (len(group)==256 or addr>>16 != group[0][0]>>16
                                      or not -32768 <= no-group[0][1] < 32768):
                            emit()
                        group.append((addr,no,typ,name))
                    emit()
                    dref = dirs.add(data)
                    links, parent, attr = (unpack_from("<I",raw,20)[0],unpack_from("<I",raw,28)[0],INVALID) if raw[0]==1 else (
                        unpack_from("<I",raw,16)[0],unpack_from("<I",raw,28)[0],unpack_from("<I",raw,36)[0])
                    if ref == self.root:
                        parent = len(lookup) + 1
                    if len(data)+3 < 8192 and attr == INVALID:
                        raw = pack("<H",1) + raw[2:16] + pack("<IIHHI",dref>>16,links,len(data)+3,dref&65535,parent)
                    else:
                        raw = pack("<H",8) + raw[2:16] + pack("<IIIIHHI",links,len(data)+3,dref>>16,parent,0,dref&65535,attr)
            addr = inos.add(raw)
            lookup[number-1] = addr
            return addr,number

        root,_ = walk(self.root,b"")
        assert all(x is not None for x in lookup)
        assert changed == {s.strip("/").encode() for s in changes}, changed
        sb = self.sb.copy()
        sb[1], sb[11] = len(lookup),root
        def here():
            return self.it+len(extra)
        sb[15] = here()
        extra.extend(inos.finish())
        sb[16] = here()
        extra.extend(dirs.finish())

        def write_index(buf):
            offsets = []
            for i in range(0,len(buf),8192):
                offsets.append(here())
                extra.extend(block(buf[i:i+8192]))
            at = here()
            extra.extend(pack("<%dQ"%len(offsets),*offsets))
            return at
        sb[17] = write_index(self.fragments)
        sb[18] = write_index(pack("<%dQ"%len(lookup),*lookup))
        sb[13] = write_index(self.index(self.idt,self.ids*4))
        xa, count, reserved = unpack_from("<QII",self.data,self.xat)
        delta = here()-xa
        extra.extend(self.data[xa:self.xat])
        sb[14] = here()
        extra.extend(pack("<QII",xa+delta,count,reserved))
        for p, in iter_unpack("<Q",self.data[self.xat+16:self.used]):
            extra.extend(pack("<Q",p+delta))
        sb[12] = here()
        return pack(SUPER,*sb),extra
