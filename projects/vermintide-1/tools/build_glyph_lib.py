"""Build the runtime glyph library for the dynamic slot system.

Covers the **full** corpus (UI + dialogue), which needs 2,615 distinct characters.
The old UI-only build produced 1,706 and left 909 characters as tofu.

Format (little endian):
    u32 magic   'VCNG'
    u32 cell    e.g. 32
    u32 count
    per glyph:  u32 codepoint, then cell*cell bytes of alpha

Font: Noto Sans SC variable (OFL), weight 600, no stroke — the Song face lost
the horizontals of characters like 手 once the cell was scaled by the renderer.
"""
import csv
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]
EXTRA = r"__WORKSPACE__\_build\corpus\vt1_extra.csv"
LORE = r"__WORKSPACE__\_build\corpus\vt1_lore.csv"
FONT = r"__LOCAL_PATH__"
OUT = r"__WORKSPACE__\_build\cn_atlas"
CELL = 32
SIZE = 31
WEIGHT = 600
SHEET_COLS = 40


def main():
    chars = set()
    for path in CORPORA:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r["status"] != "ready":
                continue
            for c in r["zh"]:
                # include punctuation as well: Chinese text uses full-width
                # ，。！？：；、（）《》 and they were all tofu with the old
                # CJK-only charset.
                if ord(c) > 127:
                    chars.add(c)
    chars = set(chars)
    # also cover characters that only appear in the hand-written supplement
    if os.path.exists(EXTRA):
        for r in csv.DictReader(open(EXTRA, encoding="utf-8")):
            for c in (r.get("zh") or ""):
                if ord(c) > 127:
                    chars.add(c)
    if os.path.exists(LORE):
        for r in csv.DictReader(open(LORE, encoding="utf-8")):
            for c in (r.get("zh") or ""):
                if ord(c) > 127:
                    chars.add(c)
    chars = sorted(chars)
    print("glyphs:", len(chars))

    font = ImageFont.truetype(FONT, SIZE)
    try:
        font.set_variation_by_axes([WEIGHT])
    except Exception as exc:      # non-variable fallback
        print("variation failed:", exc)
    os.makedirs(OUT, exist_ok=True)
    out = bytearray()
    out += b"VCNG"
    out += struct.pack("<II", CELL, len(chars))

    for ch in chars:
        cell = Image.new("L", (CELL, CELL), 0)
        d = ImageDraw.Draw(cell)
        bbox = d.textbbox((0, 0), ch, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text(((CELL - w) // 2 - bbox[0], (CELL - h) // 2 - bbox[1]), ch,
               font=font, fill=255)
        # semibold already thickens the hairline strokes; a small alpha lift is
        # enough to sit comfortably on the dark background
        a = np.array(cell, dtype=np.uint16)
        a = np.clip(a * 13 // 10, 0, 255).astype(np.uint8)
        out += struct.pack("<I", ord(ch))
        out += a.tobytes()

    path = os.path.join(OUT, "glyphs.bin")
    open(path, "wb").write(bytes(out))
    print("wrote", path, len(out), "bytes")

    # full contact sheet, so coverage can be eyeballed at a glance
    cols = SHEET_COLS
    nrows = (len(chars) + cols - 1) // cols
    sheet = Image.new("L", (CELL * cols, CELL * nrows), 0)
    for i, ch in enumerate(chars):
        o = 12 + i * (4 + CELL * CELL)
        a = np.frombuffer(bytes(out[o + 4:o + 4 + CELL * CELL]),
                          dtype=np.uint8).reshape(CELL, CELL)
        sheet.paste(Image.fromarray(a), ((i % cols) * CELL, (i // cols) * CELL))
    sheet_path = os.path.join(OUT, "glyphs_sheet.png")
    sheet.save(sheet_path)
    print("wrote", sheet_path, sheet.size)

    # and a 3x zoom of the first 24
    n = min(24, len(chars))
    strip = Image.new("L", (CELL * n, CELL), 0)
    for i in range(n):
        o = 12 + i * (4 + CELL * CELL)
        a = np.frombuffer(bytes(out[o + 4:o + 4 + CELL * CELL]),
                          dtype=np.uint8).reshape(CELL, CELL)
        strip.paste(Image.fromarray(a), (i * CELL, 0))
    strip.resize((CELL * n * 3, CELL * 3), Image.NEAREST).save(
        os.path.join(OUT, "glyphs_preview.png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
