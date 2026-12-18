# -*- coding: utf-8 -*-
"""Extract all TXTR texture pages and build 8x8 montages (64 pages per sheet).

Usage: python tools/page_scan.py [win_path] [out_dir]
Each montage cell is a page downsampled by 8x -> 256x256.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio

WIN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backup", "data.win.orig")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pages")

CELL = 256
GRID = 8
SHEET = CELL * GRID


def txtr_png_ptrs(data):
    off = data.find(b"TXTR")
    count = struct.unpack_from("<I", data, off + 8)[0]
    ptrs = struct.unpack_from("<%dI" % count, data, off + 12)
    out = []
    for p in ptrs:
        _scaled, png_ptr = struct.unpack_from("<II", data, p)
        out.append(png_ptr)
    return out


def png_len(data, p):
    """Return length of the PNG stream starting at p (walk chunks to IEND)."""
    pos = p + 8
    while True:
        ln = struct.unpack_from(">I", data, pos)[0]
        typ = data[pos + 4:pos + 8]
        pos += 12 + ln
        if typ == b"IEND":
            return pos - p


def downsample(w, h, rgba, k):
    ow, oh = w // k, h // k
    out = bytearray(ow * oh * 4)
    for y in range(oh):
        sy = y * k
        for x in range(ow):
            si = (sy * w + x * k) * 4
            di = (y * ow + x) * 4
            out[di:di + 4] = rgba[si:si + 4]
    return ow, oh, out


def main():
    data = open(WIN, "rb").read()
    ptrs = txtr_png_ptrs(data)
    os.makedirs(OUT, exist_ok=True)
    n = len(ptrs)
    print("pages:", n)
    sheets = (n + GRID * GRID - 1) // (GRID * GRID)
    for s in range(sheets):
        canvas = bytearray(b"\xff" * (SHEET * SHEET * 4))
        for idx in range(s * GRID * GRID, min(n, (s + 1) * GRID * GRID)):
            p = ptrs[idx]
            ln = png_len(data, p)
            w, h, rgba = pngio.decode_png(data[p:p + ln])
            cw, ch, small = downsample(w, h, rgba, 8)
            cell = idx - s * GRID * GRID
            cx, cy = (cell % GRID) * CELL, (cell // GRID) * CELL
            for y in range(min(ch, CELL)):
                di = ((cy + y) * SHEET + cx) * 4
                canvas[di:di + cw * 4] = small[y * cw * 4:(y + 1) * cw * 4]
            print("  page %d: %dx%d" % (idx, w, h))
        fn = os.path.join(OUT, "sheet_%02d.png" % s)
        open(fn, "wb").write(pngio.encode_png(SHEET, SHEET, bytes(canvas), level=6))
        print("wrote", fn)


if __name__ == "__main__":
    main()
