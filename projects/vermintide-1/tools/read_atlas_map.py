"""Recover glyph -> atlas-cell mapping from a screenshot of the painted atlas.

The probe paints every font-atlas texel with a coordinate code:
    R = ((x >> 4) & 31) * 8      G = ((y >> 4) & 31) * 8      B = 128
so the colour of a rendered glyph names the 16x16 atlas cell it sampled.

This reads a screenshot, isolates one text line, splits it into glyphs by
column gaps, and prints the cell each glyph came from.  With a known string the
output is the codepoint -> atlas-rect mapping, measured rather than guessed.
"""
import os
import sys

import numpy as np
from PIL import Image

ROUND = 8


def decode(color):
    r, g, b = color[:3]
    if abs(int(b) - 128) > 40:          # not painted by our probe
        return None
    cx = int(round(r / ROUND))
    cy = int(round(g / ROUND))
    if not (0 <= cx <= 31 and 0 <= cy <= 31):
        return None
    return cx, cy


def analyse(path, y0, y1, x0, x1, text=None, bg_tol=40):
    im = Image.open(path).convert('RGB')
    a = np.array(im)
    band = a[y0:y1, x0:x1]
    # a glyph pixel is clearly brighter than the dark panel background
    lum = band.astype(np.int32).sum(axis=2)
    mask = lum > 120
    cols = mask.any(axis=0)
    # split into glyphs by empty columns (letters are separated by >=1 px gap)
    runs = []
    start = None
    for i, on in enumerate(cols):
        if on and start is None:
            start = i
        elif not on and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(cols)))

    # merge runs that are closer than 2 px (parts of the same letter)
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= 2:
            merged[-1] = (merged[-1][0], r[1])
        else:
            merged.append(list(r))
    merged = [tuple(m) for m in merged if m[1] - m[0] >= 2]

    print('%s  band y=%d..%d x=%d..%d  glyph columns=%d' % (os.path.basename(path), y0, y1, x0, x1, len(merged)))
    chars = [c for c in (text or '') if c != ' ']
    out = []
    for i, (s, e) in enumerate(merged):
        sub = mask[:, s:e]
        pix = band[:, s:e][sub]
        if len(pix) == 0:
            continue
        med = np.median(pix, axis=0).astype(int)
        cell = decode(med)
        ch = chars[i] if i < len(chars) else '?'
        out.append((i, ch, e - s, tuple(med), cell))
        print('  #%-2d %-2r width=%-2d rgb=%s  cell=%s'
              % (i, ch, e - s, tuple(int(v) for v in med), cell))
    return out


if __name__ == '__main__':
    if len(sys.argv) < 6:
        print(__doc__)
        print('usage: read_atlas_map.py <png> y0 y1 x0 x1 [text]')
        sys.exit(2)
    analyse(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]),
            int(sys.argv[4]), int(sys.argv[5]),
            sys.argv[6] if len(sys.argv) > 6 else None)
