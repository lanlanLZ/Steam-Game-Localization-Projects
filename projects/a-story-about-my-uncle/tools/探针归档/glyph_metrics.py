# -*- coding: utf-8 -*-
"""Inspect glyph metrics + Texture2D export layout of ASAMUSubtitleFont pages."""
import sys, struct
sys.path.insert(0, r'__PROJECT_ROOT__')
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
from ue3pkg2 import Pkg

PKG = r'__STEAM_DIR__/steamapps/common/A Story About My Uncle/ASAMU/CookedPC/Startup_LOC_INT.upk'
def i32(b, o): return struct.unpack_from('<i', b, o)[0]

p = Pkg(PKG)
exp = {}
for e in p.exports:
    exp.setdefault((p.export_name(e), p.class_name(e)), []).append(e)

font = exp[('ASAMUSubtitleFont', 'MultiFont')][0]
data = p.logical[font['ser_off'] - p.base: font['ser_off'] - p.base + font['ser_size']]
# locate Characters payload
o = 4
while True:
    nm = p.names[i32(data, o)]
    if nm == 'None':
        o += 8; break
    size = i32(data, o + 16)
    if nm == 'Characters':
        chars = data[o + 24:o + 24 + size]
    o += 24 + size

def rec(cp):
    su, sv, us, vs, ti = struct.unpack_from('<iiiiB', chars, 4 + 21 * cp)
    vo = i32(chars, 4 + 21 * cp + 17)
    return dict(cp=cp, ch=chr(cp), U=su, V=sv, w=us, h=vs, tex=ti, vo=vo)

print('=== ascii metrics per texture')
for cp in (65, 66, 97, 120, 103, 121, 46, 44):
    print(rec(cp))
print('=== max extents per texture (all glyphs)')
import collections
per = collections.defaultdict(list)
for cp in range(len(chars) // 21 - 1):
    r = rec(cp)
    if r['w'] > 0:
        per[r['tex']].append(r)
for t, rs in per.items():
    print('tex', t, 'n', len(rs), 'maxV', max(r['V'] + r['h'] for r in rs), 'maxU', max(r['U'] + r['w'] for r in rs),
          'vo range', min(r['vo'] for r in rs), max(r['vo'] for r in rs))

print('\n=== Texture2D export layout')
for name in ('ASAMUSubtitleFont_PageA', 'ASAMUSubtitleFont_PageB'):
    for e in exp[(name, 'Texture2D')][:1]:
        d = p.logical[e['ser_off'] - p.base: e['ser_off'] - p.base + e['ser_size']]
        print(name, 'size', e['ser_size'], 'head', d[:32].hex(' '))
        o = 0
        props = []
        while True:
            nidx, nnum = i32(d, o), i32(d, o + 4)
            nm = p.names[nidx]
            if nm == 'None':
                o += 8; break
            tidx, tnum = i32(d, o + 8), i32(d, o + 12)
            tn = p.names[tidx]
            size, aidx = i32(d, o + 16), i32(d, o + 20)
            val = d[o + 24:o + 24 + size]
            props.append((nm, tn, size, aidx, val))
            o += 24 + size
        print(' props end', o, 'remaining', len(d) - o)
        for nm, tn, size, aidx, val in props:
            extra = ''
            if tn == 'IntProperty': extra = '=%d' % i32(val, 0)
            elif tn == 'ByteProperty':
                extra = '= %d / %s' % (i32(val, 0), p.names[i32(val, 0)] if 0 <= i32(val, 0) < len(p.names) else '?')
            elif tn == 'BoolProperty': extra = ' val=%d' % aidx
            print('   %-16s %-14s size=%-3d %s' % (nm, tn, size, extra))
        print(' tail head:', d[o:o + 40].hex(' '))
        print(' tail u32:', [i32(d, k) for k in range(o, min(o + 40, len(d) - 3), 4)])
