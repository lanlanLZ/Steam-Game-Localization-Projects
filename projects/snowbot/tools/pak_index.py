import struct, sys, os

class R:
    def __init__(self, d, p=0):
        self.d = d; self.p = p
    def u32(self):
        v = struct.unpack_from('<I', self.d, self.p)[0]; self.p += 4; return v
    def i32(self):
        v = struct.unpack_from('<i', self.d, self.p)[0]; self.p += 4; return v
    def i64(self):
        v = struct.unpack_from('<q', self.d, self.p)[0]; self.p += 8; return v
    def u8(self):
        v = self.d[self.p]; self.p += 1; return v
    def raw(self, n):
        v = self.d[self.p:self.p+n]; self.p += n; return v
    def fstr(self):
        n = self.i32()
        if n == 0: return ''
        if n < 0:
            s = self.d[self.p:self.p + (-n)*2].decode('utf-16-le', 'replace'); self.p += (-n)*2
            return s.rstrip('\x00')
        s = self.d[self.p:self.p+n].decode('utf-8', 'replace'); self.p += n
        return s.rstrip('\x00')

pak = sys.argv[1]
d = open(pak, 'rb').read()
size = len(d)

# footer
fo = size - 512
while fo < size:
    if struct.unpack_from('<I', d, fo)[0] == 0x5A6F12E1:
        break
    fo += 1
r = R(d, fo)
magic = r.u32(); ver = r.i32(); idx_off = r.i64(); idx_sz = r.i64(); r.raw(20)
print('version', ver, 'index', idx_off, idx_sz)

r = R(d, idx_off)
mount = r.fstr()
nument = r.i32()
print('mount', mount, 'entries', nument)
seed = struct.unpack_from('<Q', d, r.p)[0]; r.p += 8
print('seed', hex(seed))
has_phi = r.u32(); print('has_phi', has_phi)
phi_off = r.i64(); phi_sz = r.i64(); phi_hash = r.raw(20)
print('phi', phi_off, phi_sz)
has_fdi = r.u32(); print('has_fdi', has_fdi)
fdi_off = r.i64(); fdi_sz = r.i64(); fdi_hash = r.raw(20)
print('fdi', fdi_off, fdi_sz)
enc_sz = r.i32(); enc_off = r.p
print('encoded entries size', enc_sz, 'at', enc_off)

files = {}
r = R(d, fdi_off)
ndirs = r.i32()
print('dirs', ndirs)
for i in range(ndirs):
    dname = r.fstr()
    nf = r.i32()
    for j in range(nf):
        fname = r.fstr()
        eoff = r.i32()
        files[dname + fname] = eoff
print('parsed files', len(files), 'end at', r.p, 'expected', fdi_off + fdi_sz)
for k in sorted(files):
    if 'Localization/Game' in k or k.endswith('.locmeta'):
        print(' ', k, '-> enc', files[k], hex(files[k]))
open(os.path.join(os.path.dirname(pak), 'files.txt'), 'w', encoding='utf-8') if False else None
import json
json.dump(files, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('dumped')
