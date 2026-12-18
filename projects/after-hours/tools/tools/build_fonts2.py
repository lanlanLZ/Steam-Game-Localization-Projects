"""Rebuild: inject CJK glyphs into the game's bitmap fonts while PRESERVING the original ASCII glyphs.

- copies every original glyph bitmap into the new atlas (so existing English text keeps working)
- paints CJK glyphs at CJK pixel sizes
- rewrites the font record table (range 32..0x9FFF) and repoints the font texture item
"""
import json, os, struct, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gmfile import GMFile
import pngio, free_area, cjkrender

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "after_hours_zh_baked.win")
OUT = os.path.join(HERE, "after_hours_zh_full.win")
ZH_JSON = os.path.join(HERE, "l10n_distance_zh.json")
FONT_PX = {1: 25, 2: 10, 3: 7, 4: 13, 5: 17, 6: 12}
HOST_CANDIDATES = [310, 317, 16, 24, 36, 48, 12, 60, 72, 84, 96, 108, 120, 132]
RANGE_START, RANGE_END = 32, 0x9FFF
PAD = 1


def png_len_at(g, off):
    p = off + 8
    while True:
        g.f.seek(p); ln = struct.unpack(">I", g.f.read(4))[0]; typ = g.f.read(4)
        p += 12 + ln
        if typ == b"IEND":
            return p - off


def page_of(g, texid):
    txtr, _ = g.chunk(b"TXTR")
    ptr = g.u32(txtr + 12 + 4 * texid)
    return ptr, g.u32(ptr + 4), png_len_at(g, g.u32(ptr + 4))


def replace_strings(g, table):
    strg, _ = g.chunk(b"STRG")
    count = g.u32(strg + 8)
    ptrs = [g.u32(strg + 12 + 4 * i) for i in range(count)]
    changed = 0
    for it in table:
        i = it["id"]; zh = it["zh"].encode("utf-8")
        p = ptrs[i]
        g.f.seek(p); cur = struct.unpack("<I", g.f.read(4))[0]
        if len(zh) > cur:
            print("  skip id %d (%d > %d)" % (i, len(zh), cur)); continue
        g.f.seek(p); g.f.write(struct.pack("<I", len(zh)) + zh + b"\0" * (cur - len(zh)))
        changed += 1
    return changed


def build_font(g, fi, px, chars, items, cjkset):
    font_off, _ = g.chunk(b"FONT")
    fo = g.u32(font_off + 12 + 4 * fi)
    name_ptr = g.u32(fo); disp_ptr = g.u32(fo + 4); em = g.u32(fo + 8)
    bold = g.u32(fo + 12); italic = g.u32(fo + 16); hdr20 = g.u32(fo + 20)
    texptr = g.u32(fo + 28); sx = g.u32(fo + 32); sy = g.u32(fo + 36)
    gc = g.u32(fo + 40)
    gptrs = [g.u32(fo + 44 + 4 * i) for i in range(gc)]

    ox, oy, ow, oh, _a, _b, _c, _d, _e, _f, otex = struct.unpack("<11H", g.f.read(22) or b"", ) if False else (0,)*11
    g.f.seek(texptr); ox, oy, ow, oh, _t1, _t2, _t3, _t4, _b1, _b2, otex = struct.unpack("<11H", g.f.read(22))

    _p, opng_ptr, opng_len = page_of(g, otex)
    g.f.seek(opng_ptr)
    opng = g.f.read(opng_len)
    ow_px, oh_px, opix = pngio.decode_png(opng)

    recs = {}
    for gp in gptrs:
        g.f.seek(gp); raw = g.f.read(16)
        ch = struct.unpack("<H", raw[:2])[0]
        recs[ch] = raw
    space = struct.unpack("<5HhhH", recs[RANGE_START])
    line_h = space[4]

    # glyph list: (char, w, h, rgba_bytes) — original ASCII first, then CJK
    glyphs = []
    for ch, raw in sorted(recs.items()):
        c, rx, ry, gw, gh, shift, off, pad = struct.unpack("<5HhhH", raw)
        if gw == 0 or gh == 0:
            glyphs.append((ch, gw, gh, shift, off, b"\0" * 0))
            continue
        buf = bytearray(gw * gh * 4)
        for yy in range(gh):
            for xx in range(gw):
                src = ((oy + ry + yy) * ow_px + (ox + rx + xx)) * 4
                dst = (yy * gw + xx) * 4
                buf[dst:dst + 4] = opix[src:src + 4]
        glyphs.append((ch, gw, gh, shift, off, bytes(buf)))

    rendered = cjkrender.render_set(chars, px)
    for ch in chars:
        ginfo = rendered[ch][0]
        if not ginfo:
            continue
        gw, gh, alpha, minx, miny = ginfo
        gh = min(gh, line_h)
        buf = bytearray(gw * gh * 4)
        for yy in range(gh):
            for xx in range(gw):
                a = alpha[yy * gw + xx]
                if a:
                    o = (yy * gw + xx) * 4
                    buf[o] = buf[o + 1] = buf[o + 2] = 255; buf[o + 3] = a
        top = max(0, line_h - gh)
        glyphs.append((ord(ch), gw, gh, px, top, bytes(buf)))

    gmap = {it[0]: it[5] for it in glyphs}
    # shelf pack
    maxw = 500
    x = y = 0; rowh = 0; placed = []
    for item in glyphs:
        ch, gw, gh, shift, off, buf = item
        if gw == 0:
            placed.append((ch, None, shift, off, 0, 0, 0, 0)); continue
        if x + gw > maxw:
            x = 0; y += rowh + PAD; rowh = 0
        placed.append((ch, (x, y, gw, gh), shift, off, x, y, gw, gh))
        x += gw + PAD; rowh = max(rowh, gh)
    need_w = maxw
    need_h = y + rowh + PAD

    chosen = None
    for texid in [items["host"].get(fi)] + HOST_CANDIDATES:
        if texid is None:
            continue
        rect = free_area.find_free_rect(texid, need_w, min(need_h, 1024), items=items["items"])
        if not rect:
            continue
        x0, y0 = rect
        ptr, png_ptr, plen = page_of(g, texid)
        g.f.seek(png_ptr); png = g.f.read(plen)
        w, h, pix0 = pngio.decode_png(png)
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
            print("   page %d grows %d > %d, trying next" % (texid, len(enc), plen)); continue
        chosen = (texid, x0, y0, png_ptr, plen, enc)
        break
    if not chosen:
        raise RuntimeError("no host page for font %d (%dx%d)" % (fi, need_w, need_h))
    texid, x0, y0, png_ptr, plen, enc = chosen
    g.write(png_ptr, enc + b"\0" * (plen - len(enc)))
    print("   font %d host %d rect (%d,%d) %dx%d png %d -> %d" % (fi, texid, x0, y0, need_w, need_h, plen, len(enc)))

    # rebuild records + pointer table
    n = RANGE_END - RANGE_START + 1
    blob = bytearray()
    header = bytearray(44)
    struct.pack_into("<IIIII", header, 0, name_ptr, disp_ptr, em, bold, italic)
    struct.pack_into("<HBB", header, 20, RANGE_START, 1, 3)
    struct.pack_into("<I", header, 24, RANGE_END)
    struct.pack_into("<I", header, 28, texptr)
    struct.pack_into("<I", header, 32, sx); struct.pack_into("<I", header, 36, sy)
    blob += header
    ptr_at = len(blob); blob += b"\0" * (n * 4)
    offs = {}
    for item in placed:
        ch, geo, shift, off, gx, gy, gw, gh = item
        o = len(blob)
        blob += struct.pack("<5HhhH", ch, gx, gy, gw, gh, shift, off, 0)
        offs[ch] = o
    g.f.seek(0, 2); eof = g.f.tell(); base = eof + (-eof) % 16
    arr = bytearray(n * 4)
    sp = offs.get(RANGE_START, 0)
    for code in range(RANGE_START, RANGE_END + 1):
        struct.pack_into("<I", arr, (code - RANGE_START) * 4, base + offs.get(code, sp))
    blob[ptr_at:ptr_at + n * 4] = arr
    struct.pack_into("<I", blob, 40, n)
    new_off = g.append_payload(bytes(blob))
    g.write_u32(font_off + 12 + 4 * fi, new_off)
    g.write(texptr, struct.pack("<11H", x0, y0, need_w, need_h, 0, 0, need_w, need_h,
                                need_w, need_h, texid))
    return texid, x0, y0, need_w, need_h


def main():
    zh = json.load(open(ZH_JSON, encoding="utf-8"))
    chars = sorted({c for it in zh for c in it["zh"] if ord(c) > 127})
    print("strings", len(zh), "unique CJK", len(chars))
    import shutil
    shutil.copyfile(SRC, OUT)
    g = GMFile(OUT)
    try:
        print("STRG replaced", replace_strings(g, zh))
        items = {"items": free_area.load_items(SRC), "host": {1: 310, 2: 317, 3: 16, 4: 24, 5: 36, 6: 48}}
        for fi in sorted(FONT_PX):
            build_font(g, fi, FONT_PX[fi], chars, items, set(chars))
        print("final size", os.path.getsize(OUT))
    finally:
        g.close()


if __name__ == "__main__":
    main()
