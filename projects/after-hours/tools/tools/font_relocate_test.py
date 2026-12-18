# -*- coding: utf-8 -*-
"""Minimal font experiment: relocate each bitmap font's texture item to a new
(empty) rectangle on another page, byte-identical pixels, WITHOUT touching the
font struct or the glyph records.

If the game still draws all text exactly as before, then:
  * a font's texture may live anywhere (item fully controls sampling), and
  * item rewriting alone is safe.
That is the prerequisite for injecting CJK glyphs later.

Usage:
  python tools/font_relocate_test.py [--win backup/data.win.orig]
                                     [--out after_hours_font_reloc.win]
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import pngio
import crop as C
import free_area as FA

FONT_OFF = 3653632
ITEM_FMT = "<11H"

# candidate destination pages, in order of preference (known to have gaps)
PREF = [310, 317, 16, 24, 36, 48, 7, 13, 14, 0, 2]


def font_items(data):
    out = []
    for i in range(7):
        fptr = struct.unpack_from("<I", data, FONT_OFF + 12 + 4 * i)[0]
        texptr = struct.unpack_from("<I", data, fptr + 28)[0]
        vals = struct.unpack_from(ITEM_FMT, data, texptr)
        out.append((i, fptr, texptr, vals))
    return out


def tpag_offsets(data):
    tpos = data.find(b"TPAG")
    count = struct.unpack_from("<I", data, tpos + 8)[0]
    return list(struct.unpack_from("<%dI" % count, data, tpos + 12))


def main():
    win = os.path.join(ROOT, "backup", "data.win.orig")
    out = os.path.join(ROOT, "after_hours_font_reloc.win")
    argv = sys.argv[1:]
    if "--win" in argv:
        win = argv[argv.index("--win") + 1]
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]

    data = bytearray(open(win, "rb").read())
    items = C.load(win)[2]
    work_items = list(FA.load_items(win))
    ptrs = tpag_offsets(bytes(data))

    # png offsets per page
    tpos = data.find(b"TXTR")
    tcount = struct.unpack_from("<I", data, tpos + 8)[0]
    tptrs = struct.unpack_from("<%dI" % tcount, data, tpos + 12)
    png_off = [struct.unpack_from("<II", data, p)[1] for p in tptrs]

    pages = {}

    def page(tid):
        if tid not in pages:
            p = png_off[tid]
            ln = C.png_len(data, p)
            w, h, rgba = pngio.decode_png(bytes(data[p:p + ln]))
            pages[tid] = [w, h, bytearray(rgba), p, ln]
        return pages[tid]

    dirty = []
    for fi, fptr, texptr, vals in font_items(bytes(data)):
        ix, iy, iw, ih = vals[0], vals[1], vals[2], vals[3]
        src_page = vals[10]
        item_idx = (texptr - ptrs[0]) // 22 if False else None
        # find this item's index in the tpag pointer table
        for k, p in enumerate(ptrs):
            if p == texptr:
                item_idx = k
                break
        sw, sh, srgb, _, _ = page(src_page)
        # copy region
        block = bytearray(iw * ih * 4)
        for y in range(ih):
            si = ((iy + y) * sw + ix) * 4
            block[y * iw * 4:(y + 1) * iw * 4] = srgb[si:si + iw * 4]

        placed = None
        for tid in PREF:
            if tid == src_page and fi == 0:
                pass
            try:
                dw, dh, drgb, _, _ = page(tid)
            except Exception:
                continue
            rect = FA.find_free_rect(tid, iw, ih, page_w=dw, page_h=dh,
                                     ignore_item=item_idx, items=work_items)
            if rect is None:
                continue
            nx, ny = rect
            # ensure we do not stamp over the source page's own pixels we need
            for y in range(ih):
                di = ((ny + y) * dw + nx) * 4
                drgb[di:di + iw * 4] = block[y * iw * 4:(y + 1) * iw * 4]
            work_items.append(FA.TpagItem(0, (nx, ny, iw, ih, 0, 0, iw, ih, iw, ih, tid)))
            if tid not in dirty:
                dirty.append(tid)
            placed = (nx, ny, tid)
            break
        if placed is None:
            print("font %d: no free rect for %dx%d" % (fi, iw, ih))
            continue
        nx, ny, tid = placed
        struct.pack_into(ITEM_FMT, data, texptr, nx, ny, iw, ih,
                         0, 0, iw, ih, iw, ih, tid)
        print("font %d: item %d (%d,%d,%dx%d) page %d -> (%d,%d) page %d"
              % (fi, item_idx, ix, iy, iw, ih, src_page, nx, ny, tid))

    # write dirty pages back (must fit in original length)
    for tid in dirty:
        w, h, rgba, p, ln = pages[tid]
        png = pngio.encode_png(w, h, rgba, level=9)
        if len(png) > ln:
            raise SystemExit("page %d grew: %d > %d" % (tid, len(png), ln))
        data[p:p + ln] = png + b"\0" * (ln - len(png))
        print("page %d: %d -> %d bytes (pad %d)" % (tid, ln, len(png), ln - len(png)))

    open(out, "wb").write(data)
    print("wrote", out, len(data))


if __name__ == "__main__":
    main()
