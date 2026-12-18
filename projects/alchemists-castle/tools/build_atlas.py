# -*- coding: utf-8 -*-
"""Build a TMP bitmap font atlas (Alpha8 pages) from Chinese translations.

Input : 00_分析/翻译/*.json  (key -> zh text, values only used to collect chars)
Output: 02_构建/res/cjk.bin   (embedded resource consumed by ACChinese.dll)
        02_分析/font_report.txt

Bin format (little endian):
  magic  b"ACF1"
  u16 pageW, u16 pageH, u16 pageCount, u16 glyphCount
  f32 pointSize, lineHeight, ascender, descender, capHeight
  glyph records  (glyphCount x 20 bytes):
     i32 codepoint, i16 page, i16 x, i16 y, i16 w, i16 h, i16 xoff, i16 yoff, i16 xadv
  then pageCount x (pageW*pageH) bytes of alpha, rows bottom-up (Unity raw order)

Glyph coordinates are atlas pixels; y is the TOP edge measured from the TOP row
(TMP 1.0.55 does v = 1 - (glyph.y + h) / atlasHeight for the bottom vertices, see
TMP_Text::SaveGlyphVertexInfo IL_046D..IL_04F7).
"""
import json, io, os, sys, math, struct, collections

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\fonttools_pkg")
sys.path.insert(0, r"__PROJECT_ROOT__\02_构建")

from ttf_raster import Rasterizer, FlattenPen          # noqa: E402
from fontTools.ttLib import TTFont                     # noqa: E402

FONT = r"__PROJECT_ROOT__\work\SourceHanSansSC-Regular.ttf"

# ---- tunables --------------------------------------------------------------
PX         = 50      # raster em size in pixels
POINT_SIZE = float(PX)   # TMP em == PointSize, so a full-width glyph == fontSize px
ATLAS_W    = 1024
ATLAS_H    = 1024
PAD        = 3       # transparent margin inside each cell (1 px bleeds neighbour ink)
# ---------------------------------------------------------------------------

# The game's pixel font (uni0553-webfont) reports PointSize 74 with these values;
# TMP scales a glyph by fontSize / PointSize, so keeping the same metric/pointSize
# ratio keeps line height and baseline physically identical at any fontSize.
BASE_POINT = 74.0
_BASE = dict(lineHeight=83.0, ascender=61.0, descender=-24.0, capHeight=37.0)
K = PX / BASE_POINT
M = dict((k, v * K) for (k, v) in _BASE.items())

EXTRA = u"简体中文"        # strings that only exist in code


def collect_chars():
    chars = set(EXTRA)
    d = os.path.join(PROJ, "00_分析", "翻译")
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json"):
            continue
        data = json.load(io.open(os.path.join(d, name), encoding="utf-8"))
        if isinstance(data, dict):
            vals = data.values()
        else:
            vals = [r.get("zh", "") for r in data]
        for v in vals:
            for ch in v:
                if ord(ch) >= 0x2000:
                    chars.add(ch)
    return sorted(chars)


def ink_x0(ras, ch, px):
    """left bearing: same arithmetic as Rasterizer.render() so glyph.x matches ink."""
    gn = ras.cmap.get(ord(ch))
    pen = FlattenPen(max(6, int(px * 1.5)), ras.glyph_set)
    pen.draw(ras.glyph_set, gn)
    if not pen.polys:
        return 0
    scale = px / float(ras.upem)
    xs = [p[0] * scale for poly in pen.polys for p in poly]
    return int(math.floor(min(xs))) - 1


def main():
    chars = collect_chars()
    if not os.path.exists(FONT):
        raise SystemExit("font not found: " + FONT)
    ras = Rasterizer(FONT)
    missing = [c for c in chars if not ras.has(c)]

    # pack
    cells = []                       # (ch, w, h, alpha, x0, ink_top)
    for ch in chars:
        if not ras.has(ch):
            continue
        r = ras.render(ch, PX, ss=8)
        if r is None:
            continue
        cells.append((ch, r["w"], r["h"], r["alpha"], ink_x0(ras, ch, PX), r["ink_top"],
                      r["ascent_px"]))
    cells.sort(key=lambda t: (-t[2], t[0]))   # taller first -> tighter packing

    pages = [[]]                 # each page: list of placed (x, y, cell)
    cur = pages[0]
    cx = cy = rowh = 0
    for cell in cells:
        w, h = cell[1], cell[2]
        cw, chh = w + 2 * PAD, h + 2 * PAD
        if cx + cw > ATLAS_W:
            cx = 0
            cy += rowh
            rowh = 0
        if cy + chh > ATLAS_H:
            cur = []
            pages.append(cur)
            cx = cy = rowh = 0
        cur.append((cx, cy, cell))
        cx += cw
        rowh = max(rowh, chh)

    n_glyphs = sum(len(p) for p in pages)
    report = ["font=%s" % FONT, "chars=%d  glyphs=%d  missing=%d  pages=%d" %
              (len(chars), n_glyphs, len(missing), len(pages))]
    if missing:
        report.append("MISSING: " + "".join(missing))
    report.append("em=%d px  pointSize=%d  =>  %.3f em" % (PX, POINT_SIZE, PX / float(POINT_SIZE)))
    for i, p in enumerate(pages):
        report.append("page %d: %d glyphs" % (i, len(p)))

    # FaceInfo ascender must cover the tallest ink (CJK ink reaches ~0.88 em,
    # the pixel font's 0.824 em ascender would clip the first text line).
    max_yoff = max(int(round(c[6] - c[5])) for c in cells)      # asc_px - ink_top
    asc = (max_yoff + 1) * POINT_SIZE / float(PX)
    line_h = M["lineHeight"]
    if asc > line_h:                                            # never shrink line spacing
        line_h = asc + (-M["descender"])
    desc = asc - line_h
    report.append("ascender=%.3f em (max ink %d px)  descender=%.3f em  lineHeight=%.3f em"
                  % (asc / POINT_SIZE, max_yoff, desc / POINT_SIZE, line_h / POINT_SIZE))

    out = io.BytesIO()
    out.write(b"ACF1")
    out.write(struct.pack("<HHHH", ATLAS_W, ATLAS_H, len(pages), n_glyphs))
    out.write(struct.pack("<fffff", POINT_SIZE, line_h, asc, desc, M["capHeight"]))

    recs = []
    pix = []
    for page in pages:
        img = bytearray(ATLAS_W * ATLAS_H)
        for (x, y, cell) in page:
            ch, w, h, alpha, x0, ink_top, asc_px = cell
            gx, gy = x + PAD, y + PAD
            # y coordinates are top-down in our packing; convert to bottom-up below
            for row in range(h):
                src = alpha[row * w:(row + 1) * w]
                top_row = gy + row
                dst = (ATLAS_H - 1 - top_row) * ATLAS_W + gx     # bottom-up
                img[dst:dst + w] = src
            yoff = int(round(asc_px - ink_top))        # baseline -> ink top, px up
            xadv = int(round(ras.advance(ch, PX) or w))
            xadv = max(xadv, w + x0)                    # never let the advance cut ink
            recs.append((ord(ch), len(pix), gx, gy, w, h, int(x0), yoff, xadv))
        pix.append(bytes(img))

    for r in recs:
        out.write(struct.pack("<ihhhhhhhh", *r))
    for p in pix:
        out.write(p)

    dst_dir = os.path.join(PROJ, "02_构建", "res")
    if not os.path.isdir(dst_dir):
        os.makedirs(dst_dir)
    dst = os.path.join(dst_dir, "cjk.bin")
    io.open(dst, "wb").write(out.getvalue())
    report.append("bin=%s  bytes=%d" % (dst, os.path.getsize(dst)))
    io.open(os.path.join(PROJ, "00_分析", "font_report.txt"), "w",
            encoding="utf-8").write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
