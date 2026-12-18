import struct, sys, os, hashlib

PAK_MAGIC = 0x5A6F12E1

class Reader:
    def __init__(self, data, pos=0):
        self.d = data
        self.p = pos
    def i32(self):
        v = struct.unpack_from('<i', self.d, self.p)[0]; self.p += 4; return v
    def u32(self):
        v = struct.unpack_from('<I', self.d, self.p)[0]; self.p += 4; return v
    def i64(self):
        v = struct.unpack_from('<q', self.d, self.p)[0]; self.p += 8; return v
    def u8(self):
        v = self.d[self.p]; self.p += 1; return v
    def fstring(self):
        n = self.i32()
        if n == 0:
            return ''
        if n < 0:
            # UTF-16LE
            raw = self.d[self.p:self.p + (-n) * 2]; self.p += (-n) * 2
            s = raw.decode('utf-16-le', 'replace').rstrip('\x00')
            return s
        raw = self.d[self.p:self.p + n]; self.p += n
        return raw.decode('utf-8', 'replace').rstrip('\x00')

def read_pak(path):
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        head = f.read(4096)
        f.seek(max(0, size - 512))
        tail = f.read()
    # footer search: magic at some offset near end
    idx_off = idx_size = None
    for off in range(len(tail) - 4, -1, -1):
        if struct.unpack_from('<I', tail, off)[0] == PAK_MAGIC:
            r = Reader(tail, off)
            magic = r.u32(); ver = r.i32(); io = r.i64(); isz = r.i64()
            h = tail[r.p:r.p+20]
            print(f'footer at file offset {size-len(tail)+off}: version={ver} indexoffset={io} indexsize={isz}')
            idx_off, idx_size = io, isz
            break
    # header
    r = Reader(head, 0)
    magic = r.u32(); ver = r.i32(); io = r.i64(); isz = r.i64()
    h = head[r.p:r.p+20]; r.p += 20
    print(f'header: magic={magic:08X} version={ver} indexoffset={io} indexsize={isz} keysha1={h.hex()}')
    if ver >= 7:
        enc = r.u8()
        print(f'  encrypted_index={enc}')
        if ver >= 8:
            guid = [r.u32() for _ in range(4)]
            print(f'  encryption key guid={guid}')
    return ver, idx_off, idx_size

if __name__ == '__main__':
    p = sys.argv[1]
    read_pak(p)
