"""Decode the DXT5 font atlases embedded in a bundle and verify them.

The three 6887-glyph fonts in the menu bundle have atlases stored as DXT5:
1200x860, 1280x1024, 1000x860.  Everything we had been editing before was the
*uncompressed* DDS set, which the engine does not use for rendering.

This decodes DXT5 (BC3) into RGBA, then runs the geometric containment test
between the font tables and the decoded atlas, and reports whether specific
codepoints (e.g. 中) actually have pixels.
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from font_parse_both import fonts_in

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
OUT = r"__WORKSPACE__\_build\dxt"


def decode_dxt5(data, w, h):
    """BC3 -> RGBA uint8 array (h, w, 4)."""
    bw, bh = (w + 3) // 4, (h + 3) // 4
    out = np.zeros((bh * 4, bw * 4, 4), dtype=np.uint8)
    off = 0
    for by in range(bh):
        for bx in range(bw):
            a0, a1 = data[off], data[off + 1]
            bits = int.from_bytes(data[off + 2:off + 8], 'little')
            alphas = []
            for i in range(16):
                code = (bits >> (3 * i)) & 7
                if a0 > a1:
                    table = [a0, a1] + [((7 - k) * a0 + k * a1) // 7 for k in range(1, 7)]
                else:
                    table = [a0, a1] + [((5 - k) * a0 + k * a1) // 5 for k in range(1, 5)] + [0, 255]
                alphas.append(table[code])
            c0, c1 = struct.unpack_from('<HH', data, off + 8)
            idx = int.from_bytes(data[off + 10:off + 16], 'little')
            def rgb(c):
                r = (c >> 11) & 0x1F
                g = (c >> 5) & 0x3F
                b = c & 0x1F
                return np.array([r * 255 // 31, g * 255 // 63, b * 255 // 31], dtype=np.uint8)
            p0, p1 = rgb(c0), rgb(c1)
            pal = [p0, p1, ((2 * p0 + p1) // 3), ((p0 + 2 * p1) // 3)]
            for i in range(16):
                code = (idx >> (2 * i)) & 3
                px = pal[code]
                yy = by * 4 + i // 4
                xx = bx * 4 + i % 4
                out[yy, xx, :3] = px
                out[yy, xx, 3] = alphas[i]
            off += 16
    return out[:h, :w]


def main(argv):
    name = argv[1] if len(argv) > 1 else 'ec181385e7000cf1'
    data, _ = read_bundle(os.path.join(G, name))
    fonts = fonts_in(data)
    print('%s: %d fonts' % (name, len(fonts)))
    os.makedirs(OUT, exist_ok=True)
    i = 0
    while True:
        j = data.find(b'DDS ', i)
        if j < 0:
            break
        i = j + 4
        if j + 128 > len(data):
            continue
        hh = struct.unpack_from('<I', data, j + 12)[0]
        ww = struct.unpack_from('<I', data, j + 16)[0]
        pf_flags = struct.unpack_from('<I', data, j + 80)[0]
        fcc = data[j + 84:j + 88]
        if not (pf_flags & 0x4) or fcc != b'DXT5':
            continue
        if not (64 <= ww <= 4096 and 64 <= hh <= 4096):
            continue
        need = ((ww + 3) // 4) * ((hh + 3) // 4) * 16
        if j + 128 + need > len(data):
            continue
        matching = [f for f in fonts if f['atlas'] == (ww, hh)]
        if not matching:
            continue
        rgba = decode_dxt5(data[j + 128:j + 128 + need], ww, hh)
        alpha = rgba[:, :, 3]
        print('  atlas %dx%d @0x%X  ink=%.1f%%  matches %d font(s)'
              % (ww, hh, j, 100.0 * (alpha > 32).mean(), len(matching)))
        for f in matching:
            print('     font %.0fpx %d glyphs' % (f['font_size'], f['count']))
            # geometric test
            good = tot = 0
            leak = 0
            for k in range(f['count']):
                o = f['table'] + k * 32
                cp = struct.unpack_from('<I', data, o)[0]
                u, v, w2, h2 = [int(x) for x in struct.unpack_from('<4f', data, o + 4)]
                if not (33 <= cp <= 126) or w2 <= 0 or h2 <= 0:
                    continue
                if u + w2 > ww or v + h2 > hh:
                    continue
                sub = alpha[v:v + h2, u:u + w2]
                if sub.size == 0 or not (sub > 32).any():
                    continue
                tot += 1
                if (sub > 32).mean() > 0.05:
                    good += 1
            print('        rects with ink: %d/%d' % (good, tot))
            # check specific codepoints
            for ch in '中文鼠疫音量返回度地':
                for k in range(f['count']):
                    o = f['table'] + k * 32
                    if struct.unpack_from('<I', data, o)[0] != ord(ch):
                        continue
                    u, v, w2, h2 = [int(x) for x in struct.unpack_from('<4f', data, o + 4)]
                    if u + w2 <= ww and v + h2 <= hh:
                        sub = alpha[v:v + h2, u:u + w2]
                        ink = 100.0 * (sub > 32).mean() if sub.size else 0.0
                        print('        %s rect=(%d,%d,%d,%d) ink=%.1f%%'
                              % (ch, u, v, w2, h2, ink))
                    break
        from PIL import Image
        Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'dxt5_%dx%d.png' % (ww, hh)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
