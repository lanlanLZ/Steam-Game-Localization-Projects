# -*- coding: utf-8 -*-
"""Rebuild the SWF font tag so that glyph slot == (unicode - 32).

The engine maps a character to glyph index `code - 0x20` (no code table in
these DefineFont3 tags), so CJK can only render if the slot exists.  We pad
the font with empty glyph slots up to U+9FFF and drop the optional layout
table (the engine renders fine without it).

usage: python build_positional_font.py <in.gfx> <out.gfx>
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')

import gfx_header as H
from fontTools.ttLib import TTFont

FIRST = 0x20
LAST = 0x9FFF
EMPTY_GLYPH = b'\x10\x00'      # fill=1/line=0 + EndShapeRecord
FONT_ID = 3


def main(src, dst, ttf=r'__PROJECT_ROOT__\work\NotoSansSC-subset.ttf'):
    d = open(src, 'rb').read()
    start, tags = H.walk(d)
    off, code, ln, hdr = [t for t in tags if t[1] == 75 and t[2] > 40000][0]
    b = d[off + hdr:off + hdr + ln]
    nl = b[4]
    name = b[5:5 + nl]
    p = 5 + nl
    n = int.from_bytes(b[p:p + 2], 'little')
    t = p + 2
    w = 4 if b[2] & 0x08 else 2
    offs = [int.from_bytes(b[t + i * w:t + (i + 1) * w], 'little') for i in range(n + 1)]
    shapes = [b[t + offs[i]:t + offs[i + 1]] for i in range(n)]

    f = TTFont(ttf)
    cmap = f.getBestCmap()
    # FFDec writes the SWF glyphs in code order (not TTF gid order)
    codes = sorted(cmap)
    rank2shape = {i: shapes[i] for i in range(min(n, len(codes)))}
    gid2shape = {cp: rank2shape[i] for i, cp in enumerate(codes) if i in rank2shape}
    print('mapped codes', len(gid2shape))

    count = LAST - FIRST + 1
    body = bytearray()
    body += struct.pack('<HB', FONT_ID, 0x0C)          # flags: wide offsets only
    body += bytes([len(name)]) + name
    body += struct.pack('<H', count)
    table_at = len(body)
    body += b'\x00' * (4 * (count + 1))
    cur = 4 * (count + 1)
    slots = []
    for i in range(count):
        cp = FIRST + i
        shp = gid2shape.get(cp, EMPTY_GLYPH)
        slots.append(cur)
        body += shp
        cur += len(shp)
    slots.append(cur)
    for i, v in enumerate(slots):
        body[table_at + i * 4:table_at + (i + 1) * 4] = v.to_bytes(4, 'little')
    tag = H.enc_tag(75, bytes(body))
    print('tag bytes', len(tag), 'slots', count)

    res = bytearray(d[:off]) + tag + bytearray(d[off + hdr + ln:])
    res[4:8] = struct.pack('<I', len(res))
    open(dst, 'wb').write(bytes(res))
    print('wrote', dst, len(res))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
