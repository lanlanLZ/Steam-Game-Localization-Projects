"""Confirm that only the intended rectangle changed on each repacked texture page."""
import struct
import sys

sys.path.insert(0, r"__WORKSPACE__\tools")
import pngio

ORIG = r"__WORKSPACE__\backup\data.win.orig"
NEW = r"__WORKSPACE__\after_hours_zh_trial.win"

HOSTS = [(1, 310, 1440, 0, 486, 728), (2, 317, 1440, 0, 504, 132), (3, 16, 1456, 0, 512, 64),
         (4, 24, 1456, 0, 510, 210), (5, 36, 1456, 0, 494, 342), (6, 48, 1456, 0, 504, 182)]


def txtr(data):
    pos = data.find(b"TXTR")
    count = struct.unpack_from("<I", data, pos + 8)[0]
    ptrs = struct.unpack_from("<%dI" % count, data, pos + 12)
    out = {}
    for i, p in enumerate(ptrs):
        png_ptr = struct.unpack_from("<I", data, p + 4)[0]
        out[i] = png_ptr
    return out


def png_bytes(data, off):
    w, h, _px = pngio.decode_png(data[off:])
    n = pngio.png_size(data[off:])
    return w, h, data[off:off + n]


def main():
    a = open(ORIG, "rb").read()
    b = open(NEW, "rb").read()
    ta, tb = txtr(a), txtr(b)
    for font_idx, tex, x0, y0, w, h in HOSTS:
        assert ta[tex] == tb[tex], "png pointer moved on tex %d" % tex
        wa, ha, pa = png_bytes(a, ta[tex])
        wb, hb, pb = png_bytes(b, tb[tex])
        A = pngio.decode_png(pa)[2]
        B = pngio.decode_png(pb)[2]
        changed = 0
        outside = 0
        for y in range(ha):
            row = y * wa * 4
            inside_y = y0 <= y < y0 + h
            for x in range(wa):
                i = row + x * 4
                if A[i:i + 4] != B[i:i + 4]:
                    changed += 1
                    if not (inside_y and x0 <= x < x0 + w):
                        outside += 1
        print("font%d tex%d %dx%d png %d->%d bytes changed=%d outside_rect=%d"
              % (font_idx, tex, wa, ha, len(pa), len(pb), changed, outside))


if __name__ == "__main__":
    main()
