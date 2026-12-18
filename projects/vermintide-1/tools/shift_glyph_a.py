"""E1: shift the U coordinate of the *A-class* font table (ver=1, 189 glyphs).

Why a new tool: `shift_glyph_u.py` bails out unless the record version is 2
(`if ver != 2: continue`), so every earlier "u shift" experiment only touched
the `gw_body_32/64`, `gw_head_32/64` records.  The one table that is provably
consistent with a 512x512 atlas in the same bundle (E3: 96.8%, control 0.0%)
is a ver=1 record with 189 glyphs -- and it was never modified.

A shift of +96 px (nearly a fifth of the atlas) must corrupt any text drawn
from this table.  If the screen still looks identical, the renderer is not
reading these glyph rectangles, and that conclusion is finally earned.

Usage:
    shift_glyph_a.py <out-dir> <bundle> [<bundle> ...]
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle      # noqa: E402
from font_inventory2 import font_headers               # noqa: E402

SHIFT = 96.0


def patch_bundle(src, dst_dir):
    raw = open(src, "rb").read()
    magic = struct.unpack_from("<I", raw, 0)[0]
    data, _ = read_bundle(src)
    buf = bytearray(data)
    targets = [f for f in font_headers(data)
               if f["count"] == 189 and (f["atlas_w"], f["atlas_h"]) == (512, 512)
               and abs(f["size"] - 32) < 0.5]
    if not targets:
        return None
    moved = 0
    for f in targets:
        aw = f["atlas_w"]
        for k in range(f["count"]):
            o = f["table"] + k * 32
            u, v, w, h = struct.unpack_from("<4f", buf, o + 4)
            if w <= 0 or h <= 0:
                continue
            if u + w + SHIFT > aw:
                continue
            struct.pack_into("<f", buf, o + 4, u + SHIFT)
            moved += 1
    if not moved:
        return None
    diffs = sum(1 for i in range(len(data)) if data[i] != buf[i])
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, os.path.basename(src))
    size = write_bundle(dst, bytes(buf), level=1, magic=magic)
    back, _ = read_bundle(dst)
    ok = back == bytes(buf)
    print("  %-24s fonts=%d shifted=%3d changed=%4d bytes  out=%d  round-trip=%s"
          % (os.path.basename(src), len(targets), moved, diffs, size,
             "OK" if ok else "FAIL"))
    return dst if ok else None


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    out = argv[1]
    for src in argv[2:]:
        patch_bundle(src, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
