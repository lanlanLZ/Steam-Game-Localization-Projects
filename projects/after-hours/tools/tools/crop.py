# -*- coding: utf-8 -*-
"""Crop TPAG items from data.win into PNG files for inspection.

Usage:
  python tools/crop.py ITEM [ITEM...] [--scale N] [--outdir dir] [--win path]
Item index refers to TPAG order (same as item page/rect table).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_WIN = os.path.join(HERE, "backup", "data.win.orig")


def png_len(data, p):
    pos = p + 8
    while True:
        ln = struct.unpack_from(">I", data, pos)[0]
        typ = data[pos + 4:pos + 8]
        pos += 12 + ln
        if typ == b"IEND":
            return pos - p


def load(path):
    data = open(path, "rb").read()
    tpos = data.find(b"TXTR")
    tcount = struct.unpack_from("<I", data, tpos + 8)[0]
    tptrs = struct.unpack_from("<%dI" % tcount, data, tpos + 12)
    pages = [struct.unpack_from("<II", data, p)[1] for p in tptrs]
    gpos = data.find(b"TPAG")
    gcount = struct.unpack_from("<I", data, gpos + 8)[0]
    gptrs = struct.unpack_from("<%dI" % gcount, data, gpos + 12)
    items = [struct.unpack_from("<11H", data, p) for p in gptrs]
    return data, pages, items


def page_rgba(data, pages, texid):
    p = pages[texid]
    w, h, rgba = pngio.decode_png(data[p:p + png_len(data, p)])
    return w, h, rgba


def crop(w, h, rgba, x0, y0, cw, ch, scale=1):
    ow, oh = cw * scale, ch * scale
    out = bytearray(ow * oh * 4)
    for y in range(oh):
        sy = y0 + y // scale
        row = (sy * w + x0) * 4
        for x in range(ow):
            sx = x // scale
            si = row + sx * 4
            di = (y * ow + x) * 4
            out[di:di + 4] = rgba[si:si + 4]
    return ow, oh, out


def main():
    args = [a for a in sys.argv[1:]]
    scale = 1
    outdir = os.path.join(HERE, "crops")
    win = DEFAULT_WIN
    items_arg = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--scale":
            scale = int(args[i + 1]); i += 2
        elif a == "--outdir":
            outdir = args[i + 1]; i += 2
        elif a == "--win":
            win = args[i + 1]; i += 2
        else:
            items_arg.append(int(a)); i += 1
    os.makedirs(outdir, exist_ok=True)
    data, pages, items = load(win)
    cache = {}
    for idx in items_arg:
        srcx, srcy, srcw, srch, _tx, _ty, _tw, _th, _bw, _bh, texid = items[idx]
        if texid not in cache:
            cache[texid] = page_rgba(data, pages, texid)
        w, h, rgba = cache[texid]
        ow, oh, out = crop(w, h, rgba, srcx, srcy, srcw, srch, scale)
        fn = os.path.join(outdir, "item%04d_s%dx%d.png" % (idx, srcw, srch))
        open(fn, "wb").write(pngio.encode_png(ow, oh, out, level=6))
        print(fn)


if __name__ == "__main__":
    main()
