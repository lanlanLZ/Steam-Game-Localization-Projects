# -*- coding: utf-8 -*-
"""Font range probe: extend each font's character range to a different size,
with every extra slot pointing at the existing space glyph.  No new glyph
bitmaps, no texture changes, no string edits.

If all game text survives, the engine tolerates big ranges and the earlier
failures came from the glyph records themselves.  If some text disappears we
learn where the range limit sits.

font 1 -> 32..255 (224 slots)
font 2 -> 32..511 (480)
font 3 -> 32..1023 (992)
font 4 -> 32..2047 (2016)
font 5 -> 32..4095 (4064)
font 6 -> untouched (96)

Usage: python tools/font_range_probe.py [--win IN] [--out OUT]
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from gmfile import GMFile

FONT_OFF = 3653632
RANGES = {1: 255, 2: 511, 3: 1023, 4: 2047, 5: 4095}


def main():
    win = os.path.join(ROOT, "after_hours_font_test5.win")
    out = os.path.join(ROOT, "after_hours_font_range.win")
    argv = sys.argv[1:]
    if "--win" in argv:
        win = argv[argv.index("--win") + 1]
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]

    import shutil
    shutil.copyfile(win, out)
    g = GMFile(out)
    try:
        font_off, _ = g.chunk(b"FONT")
        for fi, end in RANGES.items():
            fo = g.u32(font_off + 12 + 4 * fi)
            gc = g.u32(fo + 40)
            g.f.seek(fo)
            hdr = bytearray(g.f.read(44))
            recs = []
            for i in range(gc):
                gp = g.u32(fo + 44 + 4 * i)
                g.f.seek(gp)
                recs.append(g.f.read(16))
            space = recs[0]
            n = end - 32 + 1
            blob = bytearray(hdr)
            struct.pack_into("<I", blob, 24, end)
            struct.pack_into("<I", blob, 40, n)
            ptr_at = len(blob)
            blob += b"\0" * (4 * n)
            offs = {}
            for code in range(32, end + 1):
                offs[code] = len(blob)
                if code <= 127:
                    blob += recs[code - 32]
                else:
                    blob += struct.pack("<5HhhH", code, 0, 0, 0, 0, 0, 0, 0)
            sp = offs[32]
            g.f.seek(0, 2)
            eof = g.f.tell()
            base = eof + (-eof) % 16
            for code in range(32, end + 1):
                struct.pack_into("<I", blob, ptr_at + 4 * (code - 32),
                                 base + offs.get(code, sp))
            new_off = g.append_payload(bytes(blob))
            g.write_u32(font_off + 12 + 4 * fi, new_off)
            print("font %d: range 32..%d (%d slots)" % (fi, end, n))
        print("final size", os.path.getsize(out))
    finally:
        g.close()


if __name__ == "__main__":
    main()
