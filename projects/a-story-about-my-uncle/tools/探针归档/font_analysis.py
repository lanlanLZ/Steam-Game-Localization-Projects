# -*- coding: utf-8 -*-
"""Analyse ASAMUSubtitleFont: property stream, CharRemap tail, per-page glyph stats."""
import sys, struct, os, collections
sys.path.insert(0, r'__PROJECT_ROOT__')
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
from ue3pkg2 import Pkg

PKG = r'__STEAM_DIR__/steamapps/common/A Story About My Uncle/ASAMU/CookedPC/Startup_LOC_INT.upk'

def i32(b, o): return struct.unpack_from('<i', b, o)[0]

p = Pkg(PKG)
by_name = {}
for e in p.exports:
    by_name.setdefault(p.export_name(e), []).append(e)

target = 'ASAMUSubtitleFont'
exp = [e for e in by_name[target] if p.class_name(e) == 'MultiFont'][0]
data = p.logical[exp['ser_off'] - p.base: exp['ser_off'] - p.base + exp['ser_size']]
print('export idx', exp['idx'], 'size', exp['ser_size'], 'head', data[:24].hex(' '))

# --- walk tagged properties ---
o = 4
props = []
while True:
    nidx, nnum = i32(data, o), i32(data, o + 4)
    nm = p.names[nidx]
    if nm == 'None':
        o += 8
        break
    tidx, tnum = i32(data, o + 8), i32(data, o + 12)
    tn = p.names[tidx]
    size, aidx = i32(data, o + 16), i32(data, o + 20)
    val = data[o + 24:o + 24 + size]
    props.append((nm, tn, size, aidx, val))
    o += 24 + size

print('props end at', o, 'of', len(data), 'tail', len(data) - o)
for nm, tn, size, aidx, val in props:
    extra = ''
    if nm == 'Characters':
        cnt = i32(val, 0)
        extra = 'count=%d (expect %d)' % (cnt, (size - 4) // 21)
    elif nm == 'Textures':
        cnt = i32(val, 0)
        refs = [i32(val, 4 + 4 * k) for k in range(cnt)]
        extra = 'refs=%s -> %s' % (refs, [p.export_name(p.exports[r - 1]) if r > 0 else 'imp%d' % r for r in refs])
    elif nm == 'ResolutionTestTable':
        cnt = i32(val, 0)
        extra = 'vals=%s' % [struct.unpack_from('<f', val, 4 + 4 * k)[0] for k in range(cnt)]
    elif tn == 'FloatProperty':
        extra = '=%r' % struct.unpack_from('<f', val, 0)[0]
    elif tn == 'IntProperty':
        extra = '=%d' % i32(val, 0)
    print('  %-22s %-14s size=%-6d ai=%d %s' % (nm, tn, size, aidx, extra))

tail = data[o:]
print('tail head:', tail[:64].hex(' '))
print('tail u32:', [i32(tail, k) for k in range(0, min(40, len(tail) - 3), 4)])

# hypothesis: tail = int32 count + count*(u16,u16) remap pairs + maybe padding
cnt = i32(tail, 0)
print('candidate remap count', cnt, 'need bytes', 4 + cnt * 4, 'tail has', len(tail))
if 0 < cnt < 200000 and 4 + cnt * 4 <= len(tail):
    pairs = [(struct.unpack_from('<HH', tail, 4 + 4 * k)) for k in range(min(cnt, 8))]
    print('first pairs', pairs)

# --- Characters stats ---
chars = [x for x in props if x[0] == 'Characters'][0][4]
n = i32(chars, 0)
recs = []
for k in range(n):
    su, sv, us, vs, ti = struct.unpack_from('<iiiiB', chars, 4 + 21 * k)
    vo = i32(chars, 4 + 21 * k + 17)
    recs.append((su, sv, us, vs, ti, vo))
used = [(cp, r) for cp, r in enumerate(recs) if r[2] > 0]
print('glyphs with pixels:', len(used))
per = collections.Counter(r[4] for cp, r in used)
print('per texture index:', dict(per))
for ti in sorted(per):
    ws = [r[2] for cp, r in used if r[4] == ti]
    hs = [r[3] for cp, r in used if r[4] == ti]
    print('  tex%d: n=%d w=%d..%d h=%d..%d' % (ti, len(ws), min(ws), max(ws), min(hs), max(hs)))
print('sample', used[:5], used[-5:])
