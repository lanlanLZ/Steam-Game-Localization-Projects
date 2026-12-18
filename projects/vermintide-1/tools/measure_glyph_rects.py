"""Measure each glyph's atlas rectangle from a screenshot of the painted atlas.

The probe paints the atlas with R = x/2, G = y/2, B = 128.  B is a brightness
reference: if the material tints the text, all channels scale together, so
dividing R and G by (B/128) recovers the true atlas coordinate.  For each glyph
this reports the min/max of those coordinates, i.e. the atlas rectangle it
samples -- measured from pixels, not read from any table.
"""
import sys

import numpy as np
from PIL import Image


def glyphs(band, mask, min_w=2, gap=2):
    cols = mask.any(axis=0)
    runs, start = [], None
    for i, on in enumerate(cols):
        if on and start is None:
            start = i
        elif not on and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(cols)))
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= gap:
            merged[-1] = (merged[-1][0], r[1])
        else:
            merged.append(list(r))
    return [tuple(m) for m in merged if m[1] - m[0] >= min_w]


def analyse(path, y0, y1, x0, x1, text):
    im = Image.open(path).convert('RGB')
    a = np.array(im).astype(np.float64)
    band = a[y0:y1, x0:x1]
    lum = band.sum(axis=2)
    mask = lum > 330
    # dark panel background: ignore pixels whose blue reference is too low
    chars = [c for c in text if c != ' ']
    print('line="%s"  glyphs(chars)=%d' % (text, len(chars)))
    out = []
    for i, (s, e) in enumerate(glyphs(band, mask)):
        sub = mask[:, s:e]
        pix = band[:, s:e][sub]
        if len(pix) < 4:
            continue
        b = pix[:, 2]
        ref = np.median(b)
        if ref < 20:
            continue
        k = ref / 128.0
        xs = (pix[:, 0] / k) * 2.0
        ys = (pix[:, 1] / k) * 2.0
        ch = chars[i] if i < len(chars) else '?'
        rec = (i, ch, 2 * np.percentile(xs, 5), 2 * np.percentile(ys, 5),
               2 * np.percentile(xs, 95), 2 * np.percentile(ys, 95))
        out.append(rec)
        print('  %-2d %-2r  u=%6.1f v=%6.1f  -> u2=%6.1f v2=%6.1f  (w=%5.1f h=%5.1f)'
              % (i, ch, rec[2], rec[3], rec[4], rec[5],
                 rec[4] - rec[2], rec[5] - rec[3]))
    return out


if __name__ == '__main__':
    if len(sys.argv) < 6:
        print(__doc__)
        print('usage: measure_glyph_rects.py <png> y0 y1 x0 x1 "text"')
        sys.exit(2)
    analyse(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]),
            int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
