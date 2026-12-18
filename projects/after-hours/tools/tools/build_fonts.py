"""Build the A' trial Chinese patch for After Hours.

- in-place STRG string replacement (same byte budget)
- CJK glyph atlases painted into free areas of existing texture pages (in-place PNG)
- new font structs + glyph tables appended inside the last chunk (AUDO), FONT pointers repointed
"""
import json, math, os, struct, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gmfile import GMFile
import pngio
import free_area
import cjkrender

SRC = r"__WORKSPACE__\after_hours_zh_baked.win"
OUT = r"__WORKSPACE__\after_hours_zh_full.win"
ZH_JSON = r"__WORKSPACE__\l10n_distance_zh.json"

# font index -> pixel size for CJK rendering
FONT_PX = {1: 25, 2: 10, 3: 7, 4: 13, 5: 17, 6: 12}
# page ids to try as atlas hosts (must have a free rect)
HOST_CANDIDATES = [16, 310, 317, 12, 24, 36, 48, 60, 72, 84, 96, 108, 120, 132, 144,
                   156, 168, 180, 192, 204, 216, 228, 240, 252, 264, 276, 288, 300]
RANGE_START = 32
RANGE_END = 0x9FFF


def png_len_at(g, off):
    p = off + 8
    while True:
        g.f.seek(p)
        ln = struct.unpack(">I", g.f.read(4))[0]
        typ = g.f.read(4)
        p += 12 + ln
        if typ == b"IEND":
            return p - off


def page_info(g, texid):
    txtr_off, _ = g.chunk(b"TXTR")
    count = g.u32(txtr_off + 8)
    assert 0 <= texid < count, texid
    ptr = g.u32(txtr_off + 12 + 4 * texid)
    png_ptr = g.u32(ptr + 4)
    return ptr, png_ptr, png_len_at(g, png_ptr)


def read_blob(g, off, n):
    g.f.seek(off)
    return g.f.read(n)


def replace_strings(g, table):
    strg_off, _ = g.chunk(b"STRG")
    count = g.u32(strg_off + 8)
    ptrs = [g.u32(strg_off + 12 + 4 * i) for i in range(count)]
    changed = 0
    for item in table:
        idx = item["id"]
        zh = item["zh"]
        en = item["en"]
        if zh == en:
            continue
        if idx >= count:
            raise ValueError("string id out of range: %d" % idx)
        p = ptrs[idx]
        g.f.seek(p)
        cur_len = struct.unpack("<I", g.f.read(4))[0]
        cur = g.f.read(cur_len)
        new = zh.encode("utf-8")
        if len(new) > cur_len:
            raise ValueError("id %d: zh %d bytes > budget %d" % (idx, len(new), cur_len))
        g.f.seek(p)
        g.f.write(struct.pack("<I", len(new)) + new + b"\0" * (cur_len - len(new)))
        changed += 1
    return changed


def build_font(g, font_index, px, chars, host_texid, items):
    font_off, font_len = g.chunk(b"FONT")
    fcount = g.u32(font_off + 8)
    fo = g.u32(font_off + 12 + 4 * font_index)
    name_ptr = g.u32(fo + 0)
    disp_ptr = g.u32(fo + 4)
    em = g.u32(fo + 8)
    bold = g.u32(fo + 12)
    italic = g.u32(fo + 16)
    hdr20 = g.u32(fo + 20)          # rangeStart u16 + charset + antialias
    range_start = hdr20 & 0xFFFF
    texptr = g.u32(fo + 28)
    scalex = g.u32(fo + 32)
    scaley = g.u32(fo + 36)
    glyph_count = g.u32(fo + 40)
    glyph_ptrs = [g.u32(fo + 44 + 4 * i) for i in range(glyph_count)]

    # original glyph records (indexed by char - range_start)
    recs = {}
    for i, gp in enumerate(glyph_ptrs):
        rec = read_blob(g, gp, 16)
        ch = struct.unpack("<H", rec[:2])[0]
        recs[ch] = rec

    space = struct.unpack("<5HhhH", recs[range_start])
    line_h = space[4]

    # render CJK glyphs
    t0 = time.time()
    rendered = cjkrender.render_set(chars, px)
    print("   rendered %d glyphs at px=%d in %.1fs" % (len(chars), px, time.time() - t0))

    # pack cells
    cells = []
    max_w = max((v[0][0] for v in rendered.values() if v[0]), default=px)
    cell_w = min(max_w + 1, 512)
    rows_needed = int(math.ceil(len(chars) / float(max(1, 512 // cell_w))))
    need_h = rows_needed * line_h
    need_w = (512 // cell_w) * cell_w
    if need_h > 2048:
        raise RuntimeError("font %d atlas too tall: %d" % (font_index, need_h))

    # find host page with free rect and enough PNG headroom
    order = [host_texid] + [c for c in HOST_CANDIDATES if c != host_texid]
    chosen = None
    cols = 512 // cell_w
    for texid in order:
        rect = free_area.find_free_rect(texid, need_w, need_h, items=items)
        if not rect:
            continue
        x0, y0 = rect
        ptr, png_ptr, plen = page_info(g, texid)
        g.f.seek(png_ptr)
        data = g.f.read(plen)
        w, h, pix0 = pngio.decode_png(data)
        if w != 2048 or h != 2048:
            continue
        if x0 + need_w > w or y0 + need_h > h:
            continue
        pix = bytearray(pix0)
        new_recs = {}
        for yy in range(y0, y0 + need_h):
            base = (yy * w + x0) * 4
            pix[base:base + need_w * 4] = b"\0" * (need_w * 4)
        for i, ch in enumerate(chars):
            ginfo = rendered[ch][0]
            if not ginfo:
                new_recs[ch] = None
                continue
            gw, gh, alpha, minx, miny = ginfo
            gw = min(gw, cell_w - 1)
            gh = min(gh, line_h)
            cx = i % cols
            cy = i // cols
            gx = x0 + cx * cell_w
            gy = y0 + cy * line_h
            for yy in range(gh):
                row = yy * gw
                base = ((gy + yy) * w + gx) * 4
                for xx in range(gw):
                    a = alpha[row + xx]
                    if a:
                        o = base + xx * 4
                        pix[o] = 255
                        pix[o + 1] = 255
                        pix[o + 2] = 255
                        pix[o + 3] = a
            top = line_h - gh
            if top < 0:
                top = 0
            new_recs[ch] = (gx - x0, gy - y0, gw, gh, rendered[ch][1], top)
        enc = pngio.encode_png(w, h, pix, level=9)
        if len(enc) > plen:
            continue
        chosen = (texid, x0, y0, ptr, png_ptr, plen, data, w, h, pix, enc, new_recs)
        break
    if not chosen:
        raise RuntimeError("no host page for font %d (%dx%d)" % (font_index, need_w, need_h))
    texid, x0, y0, ptr, png_ptr, plen, data, w, h, pix, enc, new_recs = chosen
    g.write(png_ptr, enc + b"\0" * (plen - len(enc)))
    print("   host page %d rect (%d,%d) %dx%d  png %d -> %d bytes" %
          (texid, x0, y0, need_w, need_h, plen, len(enc)))

    # rebuild font: blob = struct(44) + ptr array + original records + new records
    n = RANGE_END - RANGE_START + 1
    blob = bytearray()
    header = bytearray(44)
    header[0:4] = struct.pack("<I", name_ptr)
    header[4:8] = struct.pack("<I", disp_ptr)
    header[8:12] = struct.pack("<I", em)
    header[12:16] = struct.pack("<I", bold)
    header[16:20] = struct.pack("<I", italic)
    header[20:24] = struct.pack("<HBB", RANGE_START, 1, 3)  # rangeStart, charset, antialias
    header[24:28] = struct.pack("<I", RANGE_END)
    header[28:32] = struct.pack("<I", texptr)
    header[32:36] = struct.pack("<I", scalex)
    header[36:40] = struct.pack("<I", scaley)
    blob += header
    ptr_array_at = len(blob)
    blob += b"\0" * (n * 4)

    # append original records first so pointers are stable
    rec_offsets = {}
    for ch, rec in recs.items():
        off = len(blob)
        blob += rec
        rec_offsets[ch] = off

    rec_offsets_new = {}
    for ch in chars:
        geo = new_recs[ch]
        if geo is None:
            continue
        off = len(blob)
        gx, gy, gw, gh, shift, top = geo
        blob += struct.pack("<5HhhH", ord(ch), gx, gy, gw, gh, shift, top, 0)
        rec_offsets_new[ord(ch)] = off

    # blobs are appended later; compute base offset first by asking GMFile for EOF
    g.f.seek(0, 2)
    eof = g.f.tell()
    pad = (-eof) % 16
    base = eof + pad

    # fill pointer array
    space_ptr = None
    arr = bytearray(n * 4)
    for code in range(RANGE_START, RANGE_END + 1):
        if code in rec_offsets_new:
            rel = rec_offsets_new[code]
        elif code in rec_offsets:
            rel = rec_offsets[code]
        else:
            if space_ptr is None:
                space_ptr = rec_offsets.get(RANGE_START)
            rel = space_ptr
        struct.pack_into("<I", arr, (code - RANGE_START) * 4, base + rel)
    blob[ptr_array_at:ptr_array_at + n * 4] = arr
    struct.pack_into("<I", blob, 40, n)

    # append blob (extends last chunk + FORM)
    new_off = g.append_payload(bytes(blob))
    assert new_off == base, (new_off, base)

    # repoint FONT table entry
    g.write_u32(font_off + 12 + 4 * font_index, new_off)
    # retarget the font's texture page item to the atlas rect
    g.write(texptr, struct.pack("<11H", x0, y0, need_w, need_h,
                                0, 0, need_w, need_h,
                                need_w, need_h, texid))
    print("   font %d struct -> %d (range %d..%d, %d ptrs)" % (font_index, new_off, RANGE_START, RANGE_END, n))
    return texid, x0, y0, need_w, need_h


def main():
    zh = json.load(open(ZH_JSON, encoding="utf-8"))
    chars = sorted({ch for it in zh for ch in it["zh"] if ord(ch) > 127})
    print("strings:", len(zh), "unique CJK:", len(chars))

    import shutil
    shutil.copyfile(SRC, OUT)
    g = GMFile(OUT)
    try:
        before = g.form_len
        n = replace_strings(g, zh)
        print("STRG replaced:", n, "form", before, "->", g.form_len)

        items = free_area.load_items(SRC)
        hosts = []
        for idx in sorted(FONT_PX):
            host = HOST_CANDIDATES[idx % len(HOST_CANDIDATES)]
            info = build_font(g, idx, FONT_PX[idx], chars, host, items)
            hosts.append((idx,) + info)
        print("hosts:", hosts)
        print("final size", os.path.getsize(OUT))
    finally:
        g.close()


if __name__ == "__main__":
    main()
