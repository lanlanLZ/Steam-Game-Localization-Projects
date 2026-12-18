# -*- coding: utf-8 -*-
"""Minimal test #2: move each FONT struct (44-byte header + glyph pointer array)
verbatim to the appended area and repoint the FONT table entry.  Nothing else
changes: the glyph records themselves stay where they are, the texture items
stay where they are, ranges stay 32..127.

Purpose: find out whether GameMaker accepts a font struct that lives outside the
FONT chunk.  If text still renders, structs may be relocated (which is required
before we can add CJK glyphs); if text disappears, structs must stay in-chunk.

Usage:
  python tools/font_struct_move_test.py [--win IN] [--out OUT]
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from gmfile import GMFile

FONT_OFF = 3653632


def main():
    win = os.path.join(ROOT, "after_hours_font_reloc_baked.win")
    out = os.path.join(ROOT, "after_hours_font_structmove.win")
    argv = sys.argv[1:]
    if "--win" in argv:
        win = argv[argv.index("--win") + 1]
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]

    import shutil
    shutil.copyfile(win, out)
    g = GMFile(out)
    try:
        font_off, flen = g.chunk(b"FONT")
        for fi in range(7):
            fo = g.u32(font_off + 12 + 4 * fi)
            gc = g.u32(fo + 40)
            size = 44 + 4 * gc
            g.f.seek(fo)
            blob = g.f.read(size)
            new_off = g.append_payload(blob)
            g.write_u32(font_off + 12 + 4 * fi, new_off)
            print("font %d: %d bytes -> appended @%d (glyphs %d)" % (fi, size, new_off, gc))
        print("final size", os.path.getsize(out))
    finally:
        g.close()


if __name__ == "__main__":
    main()
