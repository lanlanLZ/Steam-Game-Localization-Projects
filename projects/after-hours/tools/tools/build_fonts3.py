# -*- coding: utf-8 -*-
"""Minimal test #3: add FOUR Chinese glyphs (你 好 世 界 + 在 走 廊 里 。) to fonts
1-6, extend each font's character range to cover them, and translate two
Distance strings so the result is visible in-game.

Everything else (ASCII glyphs, sizes, shifts, offsets) is preserved.

Usage:
  python tools/build_fonts3.py [--win IN] [--out OUT]
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from gmfile import GMFile
import pngio
import free_area
import cjkrender

FONT_PX = {1: 25, 2: 10, 3: 7, 4: 13, 5: 17, 6: 12}
HOST_CANDIDATES = [310, 317, 16, 24, 36, 48, 12, 60, 72, 84, 96, 108, 120, 132]
PAD = 1

import os
TEST_TEXT = [] if os.environ.get("NO_CJK") else ["走出门。", "你在走廊里。"]
# map every non-ASCII char to a compact private slot so the font range stays small
_MAP = {}
for _s in TEST_TEXT:
    for _c in _s:
        if ord(_c) > 127 and _c not in _MAP:
            _MAP[_c] = 0x500 + len(_MAP)
TEST_CHARS = sorted(_MAP.values())
RANGE_START = 32
RANGE_END = (max(TEST_CHARS) if TEST_CHARS else 127)


def enc(text):
    return "".join(chr(_MAP[c]) if ord(c) > 127 and c in _MAP else c for c in text)


STR_EDITS = {} if not TEST_TEXT else {128: enc(TEST_TEXT[0]), 132: enc(TEST_TEXT[1])}


def png_len_at(g, off):
    p = off + 8
    while True:
        g.f.seek(p)
        ln = struct.unpack(">I", g.f.read(4))[0]
        typ = g.f.read(4)
        p += 12 + ln
        if typ == b"IEND":
            return p - off


def page_of(g, texid):
    txtr, _ = g.chunk(b"TXTR")
    ptr = g.u32(txtr + 12 + 4 * texid)
    png_ptr = g.u32(ptr + 4)
    return ptr, png_ptr, png_len_at(g, png_ptr)


def replace_strings(g, table):
    strg, _ = g.chunk(b"STRG")
    count = g.u32(strg + 8)
    ptrs = [g.u32(strg + 12 + 4 * i) for i in range(count)]
    changed = 0
    for i, zh in table.items():
        b = zh.encode("utf-8")
        p = ptrs[i]
        g.f.seek(p)
        cur = struct.unpack("<I", g.f.read(4))[0]
        if len(b) > cur:
            print("  skip id %d (%d > %d)" % (i, len(b), cur))
            continue
        g.f.seek(p)
        g.f.write(struct.pack("<I", len(b)) + b + b"\0" * (cur - len(b)))
        changed += 1
    return changed


def build_font(g, fi, px, chars, items):
    font_off, _ = g.chunk(b"FONT")
    fo = g.u32(font_off + 12 + 4 * fi)
    name_ptr = g.u32(fo)
    disp_ptr = g.u32(fo + 4)
    em = g.u32(fo + 8)
    bold = g.u32(fo + 12)
    italic = g.u32(fo + 16)
    texptr = g.u32(fo + 28)
    sx = g.u32(fo + 32)
    sy = g.u32(fo + 36)
    gc = g.u32(fo + 40)
    gptrs = [g.u32(fo + 44 + 4 * i) for i in range(gc)]

    g.f.seek(texptr)
    ox, oy, ow, oh, _t1, _t2, _t3, _t4, _b1, _b2, otex = struct.unpack("<11H", g.f.read(22))

    _p, opng_ptr, opng_len = page_of(g, otex)
    g.f.seek(opng_ptr)
    ow_px, oh_px, opix = pngio.decode_png(g.f.read(opng_len))

    recs = {}
    for gp in gptrs:
        g.f.seek(gp)
        raw = g.f.read(16)
        ch = struct.unpack("<H", raw[:2])[0]
        recs[ch] = raw
    space = struct.unpack("<5HhhH", recs[RANGE_START])
    line_h = space[4]

    glyphs = []
    for ch, raw in sorted(recs.items()):
        c, rx, ry, gw, gh, shift, off, pad = struct.unpack("<5HhhH", raw)
        if gw == 0 or gh == 0:
            glyphs.append((ch, gw, gh, shift, off, b""))
            continue
        buf = bytearray(gw * gh * 4)
        for yy in range(gh):
            for xx in range(gw):
                src = ((oy + ry + yy) * ow_px + (ox + rx + xx)) * 4
                dst = (yy * gw + xx) * 4
                buf[dst:dst + 4] = opix[src:src + 4]
        glyphs.append((ch, gw, gh, shift, off, bytes(buf)))

    back = {v: k for k, v in _MAP.items()}
    rendered = cjkrender.render_set([back[c] for c in chars], px) if chars else {}
    for ch in chars:
        ginfo = rendered[back[ch]][0]
        if not ginfo:
            print("   no glyph for", ch)
            continue
        gw, gh, alpha, minx, miny = ginfo
        gh = min(gh, line_h)
        buf = bytearray(gw * gh * 4)
        for yy in range(gh):
            for xx in range(gw):
                a = alpha[yy * gw + xx]
                if a:
                    o = (yy * gw + xx) * 4
                    buf[o] = buf[o + 1] = buf[o + 2] = 255
                    buf[o + 3] = a
        top = max(0, line_h - gh)
        glyphs.append((ch, gw, gh, px, top, bytes(buf)))

    gmap = {it[0]: it[5] for it in glyphs}
    maxw = 500
    x = y = 0
    rowh = 0
    placed = []
    for item in glyphs:
        ch, gw, gh, shift, off, buf = item
        if gw == 0:
            placed.append((ch, None, shift, off, 0, 0, 0, 0))
            continue
        if x + gw > maxw:
            x = 0
            y += rowh + PAD
            rowh = 0
        placed.append((ch, (x, y, gw, gh), shift, off, x, y, gw, gh))
        x += gw + PAD
        rowh = max(rowh, gh)
    need_w = maxw
    need_h = y + rowh + PAD

    chosen = None
    for texid in HOST_CANDIDATES:
        rect = free_area.find_free_rect(texid, need_w, min(need_h, 1024),
                                        items=items)
        if not rect:
            continue
        x0, y0 = rect
        ptr, png_ptr, plen = page_of(g, texid)
        g.f.seek(png_ptr)
        w, h, pix0 = pngio.decode_png(g.f.read(plen))
        if x0 + need_w > w or y0 + need_h > h:
            continue
        pix = bytearray(pix0)
        for yy in range(y0, min(y0 + need_h, h)):
            b = (yy * w + x0) * 4
            pix[b:b + need_w * 4] = b"\0" * (need_w * 4)
        for item in placed:
            ch, geo, shift, off, gx, gy, gw, gh = item
            if geo is None:
                continue
            buf = gmap[ch]
            for yy in range(gh):
                dst = ((y0 + gy + yy) * w + x0 + gx) * 4
                pix[dst:dst + gw * 4] = buf[yy * gw * 4:(yy + 1) * gw * 4]
        enc = pngio.encode_png(w, h, pix, level=9)
        if len(enc) > plen:
            print("   page %d grows %d > %d, next" % (texid, len(enc), plen))
            continue
        chosen = (texid, x0, y0, png_ptr, plen, enc)
        break
    if not chosen:
        raise RuntimeError("no host page for font %d" % fi)
    texid, x0, y0, png_ptr, plen, enc = chosen
    g.write(png_ptr, enc + b"\0" * (plen - len(enc)))
    items.append(free_area.TpagItem(0, (x0, y0, need_w, need_h, 0, 0, need_w,
                                       need_h, need_w, need_h, texid)))
    print("   font %d host %d rect (%d,%d) %dx%d png %d -> %d"
          % (fi, texid, x0, y0, need_w, need_h, plen, len(enc)))

    n = RANGE_END - RANGE_START + 1
    blob = bytearray(44)
    struct.pack_into("<IIIII", blob, 0, name_ptr, disp_ptr, em, bold, italic)
    struct.pack_into("<HBB", blob, 20, RANGE_START, 1, 3)
    struct.pack_into("<I", blob, 24, RANGE_END)
    struct.pack_into("<I", blob, 28, texptr)
    struct.pack_into("<I", blob, 32, sx)
    struct.pack_into("<I", blob, 36, sy)
    struct.pack_into("<I", blob, 40, n)
    ptr_at = len(blob)
    blob += b"\0" * (n * 4)
    offs = {}
    for item in placed:
        ch, geo, shift, off, gx, gy, gw, gh = item
        offs[ch] = len(blob)
        blob += struct.pack("<5HhhH", ch, gx, gy, gw, gh, shift, off, 0)
    g.f.seek(0, 2)
    eof = g.f.tell()
    base = eof + (-eof) % 16
    sp = offs.get(RANGE_START, 0)
    for code in range(RANGE_START, RANGE_END + 1):
        struct.pack_into("<I", blob, ptr_at + (code - RANGE_START) * 4,
                         base + offs.get(code, sp))
    new_off = g.append_payload(bytes(blob))
    g.write_u32(font_off + 12 + 4 * fi, new_off)
    g.write(texptr, struct.pack("<11H", x0, y0, need_w, need_h, 0, 0, need_w,
                                need_h, need_w, need_h, texid))
    return texid, x0, y0, need_w, need_h


def main():
    win = os.path.join(ROOT, "after_hours_font_structmove.win")
    out = os.path.join(ROOT, "after_hours_font_test3.win")
    argv = sys.argv[1:]
    if "--win" in argv:
        win = argv[argv.index("--win") + 1]
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]

    import shutil
    shutil.copyfile(win, out)
    g = GMFile(out)
    try:
        print("chars", [hex(c) for c in TEST_CHARS], "rangeEnd", hex(RANGE_END))
        print("STRG replaced", replace_strings(g, STR_EDITS))
        items = list(free_area.load_items(out))
        for fi in sorted(FONT_PX):
            build_font(g, fi, FONT_PX[fi], TEST_CHARS, items)
        print("final size", os.path.getsize(out))
    finally:
        g.close()


if __name__ == "__main__":
    main()
