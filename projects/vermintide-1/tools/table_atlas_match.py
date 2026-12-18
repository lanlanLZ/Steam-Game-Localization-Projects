"""Decide objectively which font table belongs to which runtime atlas.

Cropping and eyeballing was ambiguous.  Use a geometric test instead: a glyph
rect must bound its ink.  For every rect we flood-fill the alpha blob that
contains the rect's ink and check whether the blob stays inside the rect.  A
correct table scores ~100%; a wrong one leaks everywhere.
"""
import os
import struct
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from font_parse_both import fonts_in

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
TEX = r"__WORKSPACE__\_build\tex"


def load_tables(bundle):
    data, _ = read_bundle(os.path.join(G, bundle))
    out = []
    for info in fonts_in(data):
        recs = {}
        for i in range(info['count']):
            o = info['table'] + i * 32
            cp = struct.unpack_from('<I', data, o)[0]
            recs[cp] = tuple(int(x) for x in struct.unpack_from('<4f', data, o + 4))
        out.append(('%.0fpx_%dx%d' % (info['font_size'], info['atlas'][0], info['atlas'][1]), recs))
    return out


def blob_contained(alpha, u, v, w, h):
    """True if the ink component touching the rect centre stays inside the rect."""
    sub = alpha[v:v + h, u:u + w]
    if sub.size == 0:
        return None
    ink = sub > 32
    if not ink.any():
        return None                       # blank glyph (space) -> skip
    # flood fill within a 1px-expanded window around the rect
    y0, y1 = max(0, v - 2), min(alpha.shape[0], v + h + 2)
    x0, x1 = max(0, u - 2), min(alpha.shape[1], u + w + 2)
    win = alpha[y0:y1, x0:x1] > 32
    seed = np.argwhere(win)
    if len(seed) == 0:
        return None
    # connected component containing the first ink pixel of the rect itself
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
    top = ys.min() + y0
    bot = ys.max() + y0
    left = xs.min() + x0
    right = xs.max() + x0
    return (top >= v and bot < v + h and left >= u and right < u + w)


def main():
    tables = load_tables('ec181385e7000cf1')
    atlases = {}
    for n in sorted(os.listdir(TEX)):
        if not n.endswith('.png') or n.endswith('_black.png') or n.endswith('_alpha.png'):
            continue
        parts = n[:-4].split('_')
        if len(parts) < 3:
            continue
        try:
            w, h = [int(x) for x in parts[1].split('x')]
        except ValueError:
            continue
        if (w, h) not in ((256, 256), (512, 256), (512, 512)):
            continue
        im = Image.open(os.path.join(TEX, n)).convert('RGBA')
        atlases[n] = np.array(im.split()[3])

    print('%-22s %-24s %s' % ('table', 'atlas', 'rects contained'))
    for tname, recs in tables:
        for aname, alpha in atlases.items():
            w, h = alpha.shape[1], alpha.shape[0]
            key = '%dx%d' % (w, h)
            if not tname.endswith(key):
                continue
            total = 0
            good = 0
            for cp in list(range(33, 60)) + [65, 66, 67, 87, 77, 97, 98, 99]:
                if cp not in recs:
                    continue
                u, v, ww, hh = recs[cp]
                if u + ww > w or v + hh > h:
                    continue
                r = blob_contained(alpha, u, v, ww, hh)
                if r is None:
                    continue
                total += 1
                if r:
                    good += 1
            if total >= 8:
                print('%-22s %-24s %3d/%3d  %5.1f%%'
                      % (tname, aname, good, total, 100.0 * good / total))


if __name__ == '__main__':
    main()
