import struct

p = r"__STEAM_LIBRARY__\steamapps\common\Project Nimbus\ProjectNimbus\Content\Paks\pakchunk0-WindowsNoEditor_p.pak"
d = open(p, 'rb').read()
IDX = 7874431
SIZE = 7540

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
    def raw(s, n):
        v = s.d[s.p:s.p+n]; s.p += n; return v
    def fstr(s):
        n = s.i32()
        if n == 0: return ''
        if n < 0:
            v = s.d[s.p:s.p+(-n)*2].decode('utf-16-le', 'replace'); s.p += (-n)*2; return v.rstrip('\x00')
        v = s.d[s.p:s.p+n].decode('utf-8', 'replace'); s.p += n; return v.rstrip('\x00')

r = R(d, IDX)
mount = r.fstr()
count = r.i32()
print('mount:', repr(mount), 'count:', count)

for i in range(min(count, 3)):
    name = r.fstr()
    off = r.i64(); size = r.i64(); unc = r.i64(); method = r.u32()
    h = r.raw(20)
    print(f'[{i}] {name}\n    off={off} size={size} unc={unc} method={method} hash={h.hex()[:16]}')
    if method != 0:
        blocks = r.i32()
        print('    blocks', blocks)
        for b in range(blocks):
            print('      ', r.i64(), r.i64())
    flags = r.u8()
    print('    flags', flags, 'pos', hex(r.p))
    if True:
        # try reading blocksize
        bs = struct.unpack_from('<I', d, r.p)[0]
        print('    next u32 (guess blocksize):', bs)
        r.p += 4
    print('    next 8 bytes:', d[r.p:r.p+8].hex())
