"""test_pngio.py -- validate pngio against real GameMaker textures.

For each of the texture pages 0, 2 and 7 inside data.win:
  1. locate its embedded PNG via the TXTR chunk pointer table,
  2. decode_png -> w, h, pixels,
  3. encode_png -> a fresh PNG stream,
  4. decode that stream again,
  5. assert the two pixel buffers are byte-for-byte identical,
  6. report sizes and wall-clock timings.

Run:  PYTHONIOENCODING=utf-8 python tools/test_pngio.py
"""

import hashlib
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pngio

DATA_WIN = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"

TXTR_OFF = 4404480          # 'TXTR' + u32 len + u32 count
TEX_IDS = (0, 2, 7)


def texture_png_bytes(f, texid):
    """Return the PNG byte stream embedded for texture page `texid`.

    Chunks are streamed straight out of data.win and the stream stops at
    IEND, so we never read more of the 767 MB file than we need.
    """
    f.seek(TXTR_OFF + 8)
    count = struct.unpack("<I", f.read(4))[0]
    if not 0 <= texid < count:
        raise IndexError("texid %d out of range (count=%d)" % (texid, count))
    f.seek(TXTR_OFF + 12 + 4 * texid)
    entry = struct.unpack("<I", f.read(4))[0]
    f.seek(entry + 4)                     # skip u32 scaled
    png_ptr = struct.unpack("<I", f.read(4))[0]
    f.seek(png_ptr)

    sig = f.read(8)
    if sig != pngio.PNG_SIGNATURE:
        raise ValueError("texid %d: no PNG signature at 0x%X" % (texid, png_ptr))
    out = bytearray(sig)
    while True:
        head = f.read(8)
        if len(head) != 8:
            raise ValueError("texid %d: PNG at 0x%X never reaches IEND"
                             % (texid, png_ptr))
        length, ctype = struct.unpack(">I4s", head)
        body = f.read(length)
        crc = f.read(4)
        if len(body) != length or len(crc) != 4:
            raise ValueError("texid %d: truncated chunk %r" % (texid, ctype))
        out += head + body + crc
        if ctype == b"IEND":
            return bytes(out)


def main():
    if not os.path.exists(DATA_WIN):
        print("FATAL: data.win not found at %s" % DATA_WIN)
        return 2

    failures = 0
    print("%-5s %-12s %12s %12s %9s %9s"
          % ("tex", "size", "orig_bytes", "new_bytes", "dec_s", "enc_s"))
    print("-" * 72)

    with open(DATA_WIN, "rb") as f:
        for texid in TEX_IDS:
            t0 = time.perf_counter()
            blob = texture_png_bytes(f, texid)
            t_read = time.perf_counter() - t0

            info = pngio.png_info(blob)
            w, h = info["width"], info["height"]

            t1 = time.perf_counter()
            w1, h1, px1 = pngio.decode_png(blob)
            t_dec1 = time.perf_counter() - t1
            assert (w1, h1) == (w, h), "IHDR mismatch for texid %d" % texid
            assert len(px1) == w * h * 4, "bad pixel buffer length"

            t2 = time.perf_counter()
            new_blob = pngio.encode_png(w, h, px1, level=9)
            t_enc = time.perf_counter() - t2

            t3 = time.perf_counter()
            w2, h2, px2 = pngio.decode_png(new_blob)
            t_dec2 = time.perf_counter() - t3

            ok = (w2 == w1 and h2 == h1 and bytes(px1) == bytes(px2))
            if not ok:
                failures += 1

            # independent cross-check: if the original PNG used filter 0 on
            # every row, the raw zlib output is exactly the pixel bytes.
            xcheck = ""
            if info["bit_depth"] == 8 and info["colour_type"] == 6:
                import zlib
                idat = bytearray()
                for ctype, body in pngio.iter_chunks(blob):
                    if ctype == b"IDAT":
                        idat += body
                    elif ctype == b"IEND":
                        break
                raw = zlib.decompress(bytes(idat))
                stride = w * 4
                filters = {raw[y * (stride + 1)] for y in range(h)}
                if filters == {0}:
                    flat = bytearray(h * stride)
                    for y in range(h):
                        base = y * (stride + 1) + 1
                        flat[y * stride:(y + 1) * stride] = raw[base:base + stride]
                    xcheck = " filter0-crosscheck=%s" % (
                        "OK" if bytes(flat) == bytes(px1) else "MISMATCH")

            print("%-5d %-12s %12d %12d %9.3f %9.3f  %s%s"
                  % (texid, "%dx%d" % (w, h), len(blob), len(new_blob),
                     t_dec1, t_enc,
                     "PASS" if ok else "FAIL", xcheck))
            print("      read=%.3fs  re-decode=%.3fs  pixels_md5=%s  png=%s"
                  % (t_read, t_dec2,
                     hashlib.md5(bytes(px1)).hexdigest()[:16],
                     "ct%d/bd%d/interlace%d"
                     % (info["colour_type"], info["bit_depth"],
                        info["interlace"])))
            if not ok:
                # locate the first differing byte to make the failure useful
                for i, (a, b) in enumerate(zip(px1, px2)):
                    if a != b:
                        print("      first diff at pixel byte %d: %d != %d"
                              % (i, a, b))
                        break

    print("-" * 72)
    if failures:
        print("RESULT: FAIL (%d texture page(s) diverged)" % failures)
        return 1
    print("RESULT: PASS - decode -> encode -> decode is byte-identical "
          "for all %d texture pages" % len(TEX_IDS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
