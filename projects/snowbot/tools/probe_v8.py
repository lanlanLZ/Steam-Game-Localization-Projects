import struct

p = r"__STEAM_DIR__\steamapps\common\Postmouse\PostMouse\Content\Paks\PostMouse-WindowsNoEditor_p.pak"
d = open(p, 'rb').read()
n = len(d)
IDX = None
ver = None
# footer
fo = n - 204
magic, ver, idx, isz = struct.unpack_from('<Iiqq', d, fo)
print('magic', hex(magic), 'ver', ver, 'idx', idx, 'size', isz)

class R:
    def __init__(s, d, p): s.d, s.p = d, p
    def i32(s):
        v = struct.unpack_from('<i', s.d, s.p)[0]; s.p += 4; return v
    def i64(s):
        v = struct.unpack_from('<q', s.d, s.p)[0]; s.p += 8; return v
    def u32(s):
        v = struct.unpack_from('<I', s.d, s.p)[0]; s.p += 4; return v
    def u8(s):
        v = s.d[s.p]; s.p += 1; return v
    def raw(s, k):
        v = s.d[s.p:s.p+k]; s.p += k; return v
    def fstr(s):
        k = s.i32()
        if k == 0: return ''
        if k < 0:
            v = s.d[s.p:s.p+(-k)*2].decode('utf-16-le', 'replace'); s.p += (-k)*2
        else:
            v = s.d[s.p:s.p+k].decode('utf-8', 'replace'); s.p += k
        return v.rstrip('\x00')

r = R(d, idx)
mount = r.fstr()
count = r.i32()
print('mount', repr(mount), 'count', count)
for i in range(2):
    start = r.p
    name = r.fstr()
    off, size, unc, method = r.i64(), r.i64(), r.i64(), r.u32()
    h = r.raw(20)
    blocks = 0
    if method != 0:
        blocks = r.i32()
        for _ in range(blocks):
            r.i64(); r.i64()
    flags = r.u8()
    bs = struct.unpack_from('<I', d, r.p)[0]
    r.p += 4
    print(f'[{i}] {name} off={off} size={size} unc={unc} method={method} flags={flags} blocksize={bs} blocks={blocks}')
    print('    str_start', hex(start), 'next', hex(r.p), 'next4', d[r.p:r.p+4].hex())
