"""Find, across bundles, which embedded DDS atlas actually belongs to a font table.

For every bundle that contains font resources, take each embedded DDS whose size
equals a declared atlas size, decode it, and run the geometric containment test
against every font table whose atlas size matches.  A correct pairing scores
close to 100%; a wrong one leaks (glyph ink crosses the rect border).

This is the search that was missing: the boot font (193 glyphs, 256x256) and
the fonts in 9e13b2414b41b842 have no atlas inside their own bundle, so their
atlas lives somewhere else.
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from font_parse_both import fonts_in
from paint_glyph_rect import find_blobs

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
FOURCC = {70: b'DXT1', 71: b'DXT1', 72: b'DXT1', 76: b'DXT5', 77: b'DXT5', 78: b'DXT5'}


def dds_to_alpha(blob):
    """blob starts at the 'DDS ' magic; supports uncompressed 32bpp only."""
    if blob[:4] != b'DDS ':
        return None
    hh = struct.unpack_from('<I', blob, 12)[0]
    ww = struct.unpack_from('<I', blob, 16)[0]
    pitch = struct.unpack_from('<I', blob, 20)[0]
    if pitch != ww * 4:
        return None
    # RGBA8 little-endian: bytes are R,G,B,A
    px = np.frombuffer(blob[128:128 + ww * hh * 4], dtype=np.uint8).reshape(hh, ww, 4)
    return px[:, :, 3]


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


def score(table, alpha):
    good = total = 0
    for cp, (u, v, w, h) in table.items():
        if not (33 <= cp <= 126):
            continue
        u, v, w, h = int(u), int(v), int(w), int(h)
        if w <= 0 or h <= 0 or u + w > alpha.shape[1] or v + h > alpha.shape[0]:
            continue
        r = blob_contained(alpha, u, v, w, h)
        if r is None:
            continue
        total += 1
        if r:
            good += 1
    return good, total


def tables_of(data):
    out = []
    for info in fonts_in(data):
        recs = {}
        for i in range(info['count']):
            o = info['table'] + i * 32
            recs[struct.unpack_from('<I', data, o)[0]] = struct.unpack_from('<4f', data, o + 4)
        out.append((info, recs))
    return out


def main(argv):
    bundles = argv[1:] or [
        '33c9b8d393acaf70', 'ec181385e7000cf1', 'eccb737d1b0361b7', 'f9818e292d7614a9',
        '9e13b2414b41b842', 'ab6453ed0d177bce',
    ]
    for name in bundles:
        path = os.path.join(G, name)
        if not os.path.exists(path):
            continue
        data, _ = read_bundle(path)
        tabs = tables_of(data)
        if not tabs:
            continue
        blobs = find_blobs(bytearray(data))
        print('=== %-22s %d fonts, %d dds blobs' % (name, len(tabs), len(blobs)))
        for off, W, H, pitch, total in blobs:
            if pitch != W * 4:
                continue
            alpha = dds_to_alpha(data[off:off + total])
            if alpha is None or alpha.shape[0] != H:
                continue
            for info, recs in tabs:
                aw, ah = info['atlas']
                if (W, H) != (aw, ah):
                    continue
                good, tot = score(recs, alpha)
                if tot >= 10:
                    flag = '  <== MATCH' if good / tot > 0.9 else ''
                    print('    blob@0x%-8X %dx%d  vs %.0fpx/%d glyphs: %d/%d (%.0f%%)%s'
                          % (off, W, H, info['font_size'], info['count'], good, tot,
                             100.0 * good / tot, flag))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
