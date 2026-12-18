"""Verify that the version-2 font resources are the ones the runtime renders with.

Version 2 layout (found in the menu bundle):

    +0   u64 type ('font')
    +8   u64 name
    +16  u32 version = 2
    +20  u32 0
    +24  u32 0
    +28  u64 size
    +36  u32 4
    +40  u32 ?            (20252)
    +44  u32 0
    +48  f32 font_size
    +52  f32 line_height
    +56  f32 ascent
    +60  f32 atlas_w
    +64  f32 atlas_h
    +68  u32 glyph_count
    +72  u32 0
    +76  glyph table: u32 codepoint + 7 x f32, stride 32

The runtime atlases were dumped earlier (512x512 RGBA8).  Run the geometric
containment test between v2 tables and those atlases: a correct pairing scores
close to 100%.
"""
import os
import struct
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
TEX = r"__WORKSPACE__\_build\tex"
TYPE_FONT = struct.pack('<Q', 0x9EFE0A916AAE7880)


def v2_fonts(data):
    out = []
    i = 0
    while True:
        j = data.find(TYPE_FONT, i)
        if j < 0:
            break
        i = j + 1
        if j + 76 + 32 * 8 > len(data):
            continue
        if struct.unpack_from('<I', data, j + 16)[0] != 2:
            continue
        fs, line, asc, aw, ah = struct.unpack_from('<5f', data, j + 48)
        count = struct.unpack_from('<I', data, j + 68)[0]
        if not (4 <= fs <= 200 and 16 <= aw <= 4096 and 0 < count < 40000):
            continue
        if j + 76 + count * 32 > len(data):
            continue
        recs = {}
        for k in range(count):
            o = j + 76 + k * 32
            cp = struct.unpack_from('<I', data, o)[0]
            recs[cp] = tuple(struct.unpack_from('<4f', data, o + 4))
        out.append(dict(off=j, font_size=fs, line=line, ascent=asc,
                        atlas=(int(aw), int(ah)), count=count, recs=recs))
    return out


def blob_contained(alpha, u, v, w, h):
    sub = alpha[v:v + h, u:u + w]
    if sub.size == 0 or not (sub > 32).any():
        return None
    y0, y1 = max(0, v - 2), min(alpha.shape[0], v + h + 2)
    x0, x1 = max(0, u - 2), min(alpha.shape[1], u + w + 2)
    win = alpha[y0:y1, x0:x1] > 32
    ys, xs = np.nonzero(sub > 32)
    sy, sx = ys[0] + v - y0, xs[0] + u - x0
    seen = np.zeros_like(win, dtype=bool)
    stack = [(sy, sx)]
    seen[sy, sx] = True
    hh, ww = win.shape
    while stack:
        cy, cx = stack.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < hh and 0 <= nx < ww and win[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                stack.append((ny, nx))
    ys, xs = np.nonzero(seen)
    return (ys.min() + y0 >= v and ys.max() + y0 < v + h
            and xs.min() + x0 >= u and xs.max() + x0 < u + w)


def main():
    data, _ = read_bundle(os.path.join(G, 'ec181385e7000cf1'))
    fonts = v2_fonts(data)
    print('version-2 fonts: %d' % len(fonts))
    for f in fonts:
        print('  @0x%-8X %.0fpx line=%.0f asc=%.0f atlas=%dx%d glyphs=%d'
              % (f['off'], f['font_size'], f['line'], f['ascent'],
                 f['atlas'][0], f['atlas'][1], f['count']))
    atlases = {}
    for n in sorted(os.listdir(TEX)):
        if not n.endswith('.png') or n.endswith('_black.png') or n.endswith('_alpha.png'):
            continue
        parts = n[:-4].split('_')
        try:
            w, h = [int(x) for x in parts[1].split('x')]
        except Exception:
            continue
        if w != h or w < 64:
            continue
        im = Image.open(os.path.join(TEX, n)).convert('RGBA')
        atlases[n] = np.array(im.split()[3])
    print('\ngeometric test (v2 table vs dumped runtime atlas):')
    for f in fonts:
        for aname, alpha in atlases.items():
            if (alpha.shape[1], alpha.shape[0]) != f['atlas']:
                continue
            good = tot = 0
            for cp in range(33, 127):
                if cp not in f['recs']:
                    continue
                u, v, w, h = [int(x) for x in f['recs'][cp]]
                if w <= 0 or h <= 0 or u + w > alpha.shape[1] or v + h > alpha.shape[0]:
                    continue
                r = blob_contained(alpha, u, v, w, h)
                if r is None:
                    continue
                tot += 1
                if r:
                    good += 1
            if tot >= 10:
                print('  %.0fpx %dx%d  vs %-22s %d/%d (%.0f%%)%s'
                      % (f['font_size'], f['atlas'][0], f['atlas'][1], aname,
                         good, tot, 100.0 * good / tot,
                         '  <== MATCH' if good / tot > 0.9 else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
