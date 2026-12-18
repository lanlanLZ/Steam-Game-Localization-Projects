import struct, sys

d = open(r"__LOCAL_PATH__", "rb").read()

class R:
    def __init__(s, d, p=0): s.d, s.p = d, p
    def i32(s):
        v = struct.unpack_from("<i", s.d, s.p)[0]; s.p += 4; return v
    def u32(s):
        v = struct.unpack_from("<I", s.d, s.p)[0]; s.p += 4; return v
    def i64(s):
        v = struct.unpack_from("<q", s.d, s.p)[0]; s.p += 8; return v
    def u8(s):
        v = s.d[s.p]; s.p += 1; return v
    def fstr(s):
        n = s.i32()
        if n == 0: return ''
        if n < 0:
            raw = s.d[s.p:s.p + (-n) * 2]; s.p += (-n) * 2
            return raw.decode('utf-16-le', 'replace').rstrip('\x00')
        raw = s.d[s.p:s.p + n]; s.p += n
        return raw.decode('utf-8', 'replace').rstrip('\x00')

r = R(d)
magic = d[:16]
print('magic', magic.hex())
r.p = 16
ver = r.u8()
print('version', ver)
off = r.i64()
print('stringTableOffset', off, hex(off))
print('pos after header', hex(r.p))
n1 = r.i32(); print('int32 @0x19 =', n1, hex(r.p))
n2 = r.i32(); print('int32 @0x1d =', n2, hex(r.p))
ns = r.fstr(); print('fstring ns =', repr(ns), hex(r.p))
n3 = r.i32(); print('int32 next =', n3, hex(r.p))
h = r.u32(); print('hash', hex(h), hex(r.p))
k = r.fstr(); print('key', repr(k), hex(r.p))
s1 = r.fstr(); print('s1', repr(s1), hex(r.p))
s2 = r.fstr(); print('s2', repr(s2), hex(r.p))
print('pos', hex(r.p), 'target', hex(off))
