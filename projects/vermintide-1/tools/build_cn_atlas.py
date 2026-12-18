"""Build the first Chinese atlas: original 512x512 font atlas + CJK glyph cells.

The atlas has 141 completely free rows at the bottom (rows 371..511, measured
on the menu atlas), so Chinese glyphs can be painted there without touching a
single Latin glyph.

Layout: 26x26 cells, 19 per row, starting at y=372.  A slot record in the
running engine points at one cell; the DLL rewrites those records so codepoints
0x80..0x80+N-1 sample the cells.

Outputs (next to the DLL):
    atlas_cn.bin   512*512*4 RGBA, original atlas + the cells
    atlas_ref.bin  first 4 KB of the *original* atlas, used by the DLL to
                   recognise which of the uploaded 512x512 textures is this one
    slots.txt      slot codepoint, u, v, w, h for each cell
"""
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle                       # noqa: E402
from e3_atlas_match import dds_blobs, decode_alpha        # noqa: E402

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle", "ec181385e7000cf1")
ATLAS_OFF = 0x185F3D          # the 512x512 uncompressed atlas that pairs with the 32px font
FONT = r"__LOCAL_PATH__"
OUT = r"__WORKSPACE__\_build\cn_atlas"

CELL = 32
COLS = 512 // CELL
Y0 = 372
SLOT_BASE = 0xC0        # À..ÿ: all defined in Latin-1, never used by the English UI
CHARS = "主音量乐设置字幕关闭应用默认确认返回"


def load_atlas():
    data, _ = read_bundle(BUNDLE)
    blobs = {o: i for o, i in dds_blobs(data)}
    info = blobs[ATLAS_OFF]
    px = np.frombuffer(data[ATLAS_OFF + 128:ATLAS_OFF + 128 + 512 * 512 * 4], dtype=np.uint8)
    return px.reshape(512, 512, 4).copy(), info


def main():
    atlas, info = load_atlas()
    print("atlas %dx%d fourcc=%r" % (512, 512, info["fourcc"]))
    os.makedirs(OUT, exist_ok=True)

    original = atlas.copy()
    slots = []
    font = ImageFont.truetype(FONT, 28)

    for i, ch in enumerate(CHARS):
        col, row = i % COLS, i // COLS
        u, v = col * CELL, Y0 + row * CELL
        cell = Image.new("L", (CELL, CELL), 0)
        d = ImageDraw.Draw(cell)
        bbox = d.textbbox((0, 0), ch, font=font, stroke_width=1)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text(((CELL - w) // 2 - bbox[0], (CELL - h) // 2 - bbox[1]), ch,
               font=font, fill=255, stroke_width=1, stroke_fill=255)
        a = np.array(cell, dtype=np.uint8)
        # white glyph, alpha = coverage; add into the atlas cell (overwrite)
        atlas[v:v + CELL, u:u + CELL, 0] = 255
        atlas[v:v + CELL, u:u + CELL, 1] = 255
        atlas[v:v + CELL, u:u + CELL, 2] = 255
        atlas[v:v + CELL, u:u + CELL, 3] = a
        slots.append((SLOT_BASE + i, u, v, CELL, CELL, ch))
        print("  slot U+%04X %s -> (%d,%d) %dx%d" % (0x80 + i, ch, u, v, CELL, CELL))

    open(os.path.join(OUT, "atlas_cn.bin"), "wb").write(atlas.tobytes())
    open(os.path.join(OUT, "atlas_ref.bin"), "wb").write(original[:512 * 4].tobytes())
    # a 512x128 stamp that the DLL blits into *any* font atlas at y=Y0.
    # 128 rows = up to 64 cells at 32px, and still leaves the last 12 rows of
    # the atlas untouched.  Blitting beats replacing the whole atlas: the game
    # uploads several font atlases (body/head/...), each with its own glyph
    # layout, and only the bottom strip is guaranteed to be free in all of them.
    STRIP_ROWS = 128
    strip = np.zeros((STRIP_ROWS, 512, 4), dtype=np.uint8)
    for i, (slot, u, v, w, h, ch) in enumerate(slots):
        strip[v - Y0:v - Y0 + h, u:u + w] = atlas[v:v + h, u:u + w]
    open(os.path.join(OUT, "cjk_strip.bin"), "wb").write(strip.tobytes())
    with open(os.path.join(OUT, "slots.txt"), "w", encoding="utf-8") as f:
        for s in slots:
            f.write("%d %d %d %d %d %s\n" % s)
    with open(os.path.join(OUT, "cn_slots.txt"), "w", encoding="utf-8") as f:
        # one line per glyph: cp slot u v w h advance
        for i, (slot, u, v, w, h, ch) in enumerate(slots):
            f.write("%d %d %d %d %d %d %d\n" % (ord(ch), slot, u, v, w, h, CELL))

    # preview: the patched strip, scaled up
    strip = atlas[Y0:Y0 + CELL, 0:CELL * min(len(CHARS), COLS)]
    Image.fromarray(strip).resize((strip.shape[1] * 2, strip.shape[0] * 2),
                                  Image.NEAREST).save(os.path.join(OUT, "preview_strip.png"))
    print("wrote atlas_cn.bin (%d bytes), atlas_ref.bin, slots.txt"
          % os.path.getsize(os.path.join(OUT, "atlas_cn.bin")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
