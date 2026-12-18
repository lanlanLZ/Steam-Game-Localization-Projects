import sys, os, struct
BASE = r'__PROJECT_ROOT__'
sys.path.insert(0, BASE)
from ue3pkg2 import Pkg
from dxt5 import dxt5_decode_alpha

PKG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'work', 'Startup_LOC_INT_patched_rawblocks_ascii.upk')
p = Pkg(PKG)


def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]


e = p.exports[36]
blob = p.logical[p.lo(e['ser_off']):p.lo(e['ser_off']) + e['ser_size']]
o = 4
tags = {}
while True:
    nm = p.names[i32(blob, o)]
    if nm == 'None':
        o += 8
        break
    tags[nm] = blob[o + 24:o + 24 + i32(blob, o + 16)]
    o += 24 + i32(blob, o + 16)
chars = tags['Characters']
n = i32(chars, 0)
recs = []
for k in range(n):
    off = 4 + 21 * k
    u, v, w, h = struct.unpack_from('<iiii', chars, off)
    ti = chars[off + 16]
    vo = i32(chars, off + 17)
    recs.append((u, v, w, h, ti, vo))
remap = {}
cnt = i32(blob, o)
for k in range(cnt):
    cp, idx = struct.unpack_from('<HH', blob, o + 4 + 4 * k)
    remap[cp] = idx

pages = {}
for idx in (247, 248, 249, 250):
    pe = p.exports[idx]
    pb = p.logical[p.lo(pe['ser_off']):p.lo(pe['ser_off']) + pe['ser_size']]
    sx, sy = i32(pb, 28), i32(pb, 56)
    pages[idx] = (sx, sy, dxt5_decode_alpha(pb[pe['ser_size'] - sx * sy:], sx, sy))

order = list(range(4))
pages_by_tex = [pages[247], pages[248], pages[249], pages[250]]
per_group = n // 3
print('records', n, 'per_group', per_group, 'remap', cnt, 'groups 3')

bad = 0
checked = 0
for cp, idx in sorted(remap.items()):
    for g in range(3):
        r = recs[idx + g * per_group]
        u, v, w, h, ti, vo = r
        sx, sy, alpha = pages_by_tex[ti]
        ink = 0
        for yy in range(h):
            row = (v + yy) * sx + u
            for xx in range(w):
                if alpha[row + xx] > 32:
                    ink += 1
        checked += 1
        if ink == 0:
            bad += 1
            if bad < 12:
                print('  EMPTY cp=%d(%s) g=%d rec=%s page=%d' % (cp, chr(cp), g, r, 247 + ti))
print('checked', checked, 'empty', bad)
