"""pngio.py -- a small, dependency-free PNG codec for 8-bit images.

Pure Python standard library only (struct / zlib).  Designed for the
GameMaker data.win texture pipeline: read an embedded 2048x2048 RGBA PNG,
edit pixels, write a valid PNG back.

Public API
----------
decode_png(data)            -> (w, h, bytearray RGBA8, row-major)
encode_png(w, h, pixels, level=9) -> bytes
png_size(data)              -> int, byte length of the PNG stream (through IEND)
png_info(data)              -> dict with IHDR fields
iter_chunks(data)           -> generator of (type: bytes, body: bytes)

Supported on decode: colour types 0/2/3/4/6 at bit depth 8, non-interlaced.
Clear PNGError is raised for 16-bit, sub-8-bit or interlaced images.
Encode always writes colour type 6 (RGBA8), non-interlaced, with an adaptive
per-row filter choice among None / Sub / Up / Paeth.
"""

import struct
import zlib

__all__ = [
    "PNGError",
    "PNG_SIGNATURE",
    "decode_png",
    "encode_png",
    "png_size",
    "png_info",
    "iter_chunks",
    "CHANNELS",
]

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# channels per pixel for the colour types we understand
CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
# human readable names, used in error messages
CT_NAMES = {0: "greyscale", 2: "truecolour", 3: "palette",
            4: "greyscale+alpha", 6: "truecolour+alpha"}


class PNGError(ValueError):
    """Raised when the input is not a PNG we can handle."""


# --------------------------------------------------------------------------
# chunk level helpers
# --------------------------------------------------------------------------

def iter_chunks(data):
    """Yield (chunk_type, chunk_body) for every chunk, stopping after IEND."""
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise PNGError("PNG data must be bytes-like")
    n = len(data)
    if n < 8 or bytes(data[:8]) != PNG_SIGNATURE:
        raise PNGError("not a PNG stream (bad 8-byte signature)")
    pos = 8
    while True:
        if pos + 8 > n:
            raise PNGError("truncated PNG: missing chunk header at offset %d" % pos)
        length, ctype = struct.unpack_from(">I4s", data, pos)
        body_start = pos + 8
        body_end = body_start + length
        if body_end + 4 > n:
            raise PNGError(
                "truncated PNG: chunk %r at offset %d claims %d bytes but only %d remain"
                % (ctype, pos, length, n - body_start))
        yield ctype, bytes(data[body_start:body_end])
        pos = body_end + 4          # skip CRC
        if ctype == b"IEND":
            return


def png_size(data):
    """Return the total byte length of the PNG stream, signature through IEND."""
    n = len(data)
    if n < 8 or bytes(data[:8]) != PNG_SIGNATURE:
        raise PNGError("not a PNG stream (bad 8-byte signature)")
    pos = 8
    while True:
        if pos + 8 > n:
            raise PNGError("truncated PNG: missing chunk header at offset %d" % pos)
        length, ctype = struct.unpack_from(">I4s", data, pos)
        pos += 12 + length
        if pos > n:
            raise PNGError("truncated PNG: chunk %r overruns the buffer" % (ctype,))
        if ctype == b"IEND":
            return pos


def png_info(data):
    """Parse the IHDR (and PLTE/tRNS presence) and return a dict."""
    info = {"width": 0, "height": 0, "bit_depth": 0, "colour_type": -1,
            "compression": 0, "filter": 0, "interlace": 0,
            "has_palette": False, "has_trns": False}
    seen_ihdr = False
    for ctype, body in iter_chunks(data):
        if ctype == b"IHDR":
            if len(body) != 13:
                raise PNGError("bad IHDR length %d" % len(body))
            (w, h, bd, ct, comp, filt, inter) = struct.unpack(">IIBBBBB", body)
            info.update(width=w, height=h, bit_depth=bd, colour_type=ct,
                        compression=comp, filter=filt, interlace=inter)
            seen_ihdr = True
        elif ctype == b"PLTE":
            info["has_palette"] = True
        elif ctype == b"tRNS":
            info["has_trns"] = True
        elif ctype == b"IEND":
            break
    if not seen_ihdr:
        raise PNGError("PNG has no IHDR chunk")
    return info


# --------------------------------------------------------------------------
# decoding
# --------------------------------------------------------------------------

def decode_png(data):
    """Decode a PNG into (width, height, pixel bytearray) as RGBA8.

    The returned bytearray is exactly width*height*4 bytes, row-major,
    top row first, four channels in R, G, B, A order.
    """
    width = height = 0
    bit_depth = colour_type = interlace = -1
    palette = b""          # raw PLTE body: RGB triples
    trns = b""             # raw tRNS body
    idat = []              # compressed stream pieces
    seen_ihdr = False

    for ctype, body in iter_chunks(data):
        if ctype == b"IHDR":
            if seen_ihdr:
                raise PNGError("multiple IHDR chunks")
            if len(body) != 13:
                raise PNGError("bad IHDR length %d" % len(body))
            (width, height, bit_depth, colour_type,
             comp, filt, interlace) = struct.unpack(">IIBBBBB", body)
            seen_ihdr = True
            if width == 0 or height == 0:
                raise PNGError("invalid image size %dx%d" % (width, height))
            if comp != 0:
                raise PNGError("unsupported compression method %d" % comp)
            if filt != 0:
                raise PNGError("unsupported filter method %d" % filt)
            if interlace != 0:
                raise PNGError("interlaced (Adam7) PNGs are not supported")
            if bit_depth != 8:
                raise PNGError(
                    "unsupported bit depth %d (only 8-bit PNGs are supported)"
                    % bit_depth)
            if colour_type not in CHANNELS:
                raise PNGError("unsupported colour type %d" % colour_type)
        elif ctype == b"PLTE":
            palette = body
        elif ctype == b"tRNS":
            trns = body
        elif ctype == b"IDAT":
            idat.append(body)
        elif ctype == b"IEND":
            break
        elif ctype[0] & 0x20 == 0:
            # unknown *critical* chunk: we cannot safely ignore it
            raise PNGError("unknown critical chunk %r" % (ctype,))

    if not seen_ihdr:
        raise PNGError("PNG has no IHDR chunk")
    if not idat:
        raise PNGError("PNG has no IDAT data")

    stride = width * CHANNELS[colour_type]
    expected = height * (stride + 1)      # +1 filter-type byte per row
    try:
        raw = zlib.decompress(b"".join(idat))
    except zlib.error as exc:
        raise PNGError("corrupt IDAT stream: %s" % (exc,)) from None
    if len(raw) != expected:
        raise PNGError(
            "decompressed size %d does not match expected %d (%dx%d, colour type %d)"
            % (len(raw), expected, width, height, colour_type))

    pixels = _unfilter(raw, stride, height, CHANNELS[colour_type])

    # --- convert to RGBA8 ------------------------------------------------
    if colour_type == 6:
        return width, height, pixels

    if colour_type == 2:
        return width, height, _rgb_to_rgba(pixels, width * height)

    if colour_type == 0:
        return width, height, _grey_to_rgba(pixels, width * height, False)

    if colour_type == 4:
        return width, height, _grey_to_rgba(pixels, width * height, True)

    # colour_type == 3: palette
    if not palette:
        raise PNGError("palette image without a PLTE chunk")
    ncol = len(palette) // 3
    if ncol == 0:
        raise PNGError("empty PLTE chunk")
    # build a flat lookup table: 256 entries of 4 bytes each
    lut = bytearray(256 * 4)
    for i in range(256):
        if i < ncol:
            lut[i * 4] = palette[i * 3]
            lut[i * 4 + 1] = palette[i * 3 + 1]
            lut[i * 4 + 2] = palette[i * 3 + 2]
            lut[i * 4 + 3] = trns[i] if i < len(trns) else 255
        else:
            # out-of-range index: transparent black (safe fallback)
            lut[i * 4 + 3] = 0
    out = bytearray(width * height * 4)
    o = 0
    for idx in pixels:
        p = idx << 2
        out[o] = lut[p]
        out[o + 1] = lut[p + 1]
        out[o + 2] = lut[p + 2]
        out[o + 3] = lut[p + 3]
        o += 4
    return width, height, out


def _unfilter(raw, stride, height, bpp):
    """Reverse the per-row filters; return a flat bytearray of pixel bytes."""
    out = bytearray(stride * height)
    prev = bytes(stride)          # previous *reconstructed* row
    pos = 0
    out_pos = 0
    for _y in range(height):
        ft = raw[pos]
        pos += 1
        line = raw[pos:pos + stride]
        pos += stride

        if ft == 0:
            out[out_pos:out_pos + stride] = line
            prev = bytes(line)
            out_pos += stride
            continue

        cur = bytearray(line)
        if ft == 1:                       # Sub
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i - bpp]) & 0xFF
        elif ft == 2:                     # Up
            for i in range(stride):
                cur[i] = (cur[i] + prev[i]) & 0xFF
        elif ft == 3:                     # Average
            for i in range(bpp):
                cur[i] = (cur[i] + (prev[i] >> 1)) & 0xFF
            for i in range(bpp, stride):
                cur[i] = (cur[i] + ((cur[i - bpp] + prev[i]) >> 1)) & 0xFF
        elif ft == 4:                     # Paeth
            for i in range(bpp):
                cur[i] = (cur[i] + prev[i]) & 0xFF   # a=c=0 -> b
            for i in range(bpp, stride):
                a = cur[i - bpp]
                b = prev[i]
                c = prev[i - bpp]
                p = a + b - c
                pa = p - a
                pb = p - b
                pc = p - c
                if pa < 0:
                    pa = -pa
                if pb < 0:
                    pb = -pb
                if pc < 0:
                    pc = -pc
                if pa <= pb and pa <= pc:
                    pr = a
                elif pb <= pc:
                    pr = b
                else:
                    pr = c
                cur[i] = (cur[i] + pr) & 0xFF
        else:
            raise PNGError("invalid filter type %d on row %d" % (ft, _y))

        out[out_pos:out_pos + stride] = cur
        prev = bytes(cur)
        out_pos += stride
    return out


def _rgb_to_rgba(src, npix):
    out = bytearray(npix * 4)
    o = 0
    i = 0
    for _ in range(npix):
        out[o] = src[i]
        out[o + 1] = src[i + 1]
        out[o + 2] = src[i + 2]
        out[o + 3] = 255
        o += 4
        i += 3
    return out


def _grey_to_rgba(src, npix, has_alpha):
    out = bytearray(npix * 4)
    o = 0
    i = 0
    if has_alpha:
        for _ in range(npix):
            g = src[i]
            out[o] = g
            out[o + 1] = g
            out[o + 2] = g
            out[o + 3] = src[i + 1]
            o += 4
            i += 2
    else:
        for _ in range(npix):
            g = src[i]
            out[o] = g
            out[o + 1] = g
            out[o + 2] = g
            out[o + 3] = 255
            o += 4
            i += 1
    return out


# --------------------------------------------------------------------------
# encoding
# --------------------------------------------------------------------------

# how many sample positions to use when scoring a candidate filter
_SAMPLE_POINTS = 512


def _filtered_bytes(ft, raw, prev, bpp, stride):
    """Return the filtered row for one of the filter types we emit."""
    if ft == 0:
        return bytes(raw)
    cur = bytearray(raw)
    if ft == 1:
        for i in range(bpp, stride):
            # Sub predicts from the ORIGINAL left byte, not the filtered one
            cur[i] = (cur[i] - raw[i - bpp]) & 0xFF
    elif ft == 2:
        for i in range(stride):
            cur[i] = (cur[i] - prev[i]) & 0xFF
    else:  # ft == 4
        for i in range(bpp):
            cur[i] = (cur[i] - prev[i]) & 0xFF
        for i in range(bpp, stride):
            a = raw[i - bpp]
            b = prev[i]
            c = prev[i - bpp]
            p = a + b - c
            pa = p - a
            pb = p - b
            pc = p - c
            if pa < 0:
                pa = -pa
            if pb < 0:
                pb = -pb
            if pc < 0:
                pc = -pc
            if pa <= pb and pa <= pc:
                pr = a
            elif pb <= pc:
                pr = b
            else:
                pr = c
            cur[i] = (cur[i] - pr) & 0xFF
    return bytes(cur)


def _score_sample(ft, raw, prev, bpp, stride, step):
    """Cheap cost estimate for a filter: sum of |signed byte| over samples."""
    s = 0
    if ft == 0:
        for i in range(0, stride, step):
            v = raw[i]
            s += v if v < 128 else 256 - v
    elif ft == 1:
        for i in range(bpp, stride, step):
            v = (raw[i] - raw[i - bpp]) & 0xFF
            s += v if v < 128 else 256 - v
        # the first `bpp` bytes of a Sub row are unfiltered
        for i in range(0, bpp, step):
            v = raw[i]
            s += v if v < 128 else 256 - v
    elif ft == 2:
        for i in range(0, stride, step):
            v = (raw[i] - prev[i]) & 0xFF
            s += v if v < 128 else 256 - v
    else:  # 4
        for i in range(0, stride, step):
            if i < bpp:
                pr = prev[i]
            else:
                a = raw[i - bpp]
                b = prev[i]
                c = prev[i - bpp]
                p = a + b - c
                pa = p - a
                pb = p - b
                pc = p - c
                if pa < 0:
                    pa = -pa
                if pb < 0:
                    pb = -pb
                if pc < 0:
                    pc = -pc
                if pa <= pb and pa <= pc:
                    pr = a
                elif pb <= pc:
                    pr = b
                else:
                    pr = c
            v = (raw[i] - pr) & 0xFF
            s += v if v < 128 else 256 - v
    return s


def _choose_filter(raw, prev, bpp, stride):
    """Pick the filter with the lowest sampled cost.

    Practical heuristic: compare None / Sub / Up / Paeth on a spread of <=512
    sample positions.  Two fast paths cover the overwhelmingly common cases in
    texture pages (flat rows), where they are exact and cost nothing.
    """
    if raw == prev:                 # Up -> all zero bytes, smallest possible
        return 2
    if not any(raw):                # blank row, None is already all zeros
        return 0
    step = 1 if stride <= _SAMPLE_POINTS else stride // _SAMPLE_POINTS
    best_ft = 0
    best = _score_sample(0, raw, prev, bpp, stride, step)
    for ft in (1, 2, 4):
        sc = _score_sample(ft, raw, prev, bpp, stride, step)
        if sc < best:
            best = sc
            best_ft = ft
    return best_ft


def encode_png(width, height, pixels, level=9, filter_mode="auto"):
    """Encode RGBA8 pixels (bytearray/bytes, length w*h*4) into a PNG stream.

    Output is colour type 6 (RGBA8), non-interlaced, single IDAT.  With the
    default ``filter_mode="auto"`` a per-row adaptive filter (None/Sub/Up/
    Paeth) is chosen with a sampled heuristic.  ``filter_mode="none"`` writes
    filter 0 on every row, which matches how the game's own texture pages are
    stored and is the safest choice if a consumer rejects filtered rows.
    """
    if width <= 0 or height <= 0:
        raise PNGError("invalid image size %dx%d" % (width, height))
    if filter_mode not in ("auto", "none"):
        raise PNGError("filter_mode must be 'auto' or 'none'")
    need = width * height * 4
    if len(pixels) != need:
        raise PNGError("pixel buffer has %d bytes, expected %d (%dx%d RGBA8)"
                       % (len(pixels), need, width, height))

    stride = width * 4
    bpp = 4
    rows = bytearray(height * (stride + 1))
    prev = bytes(stride)             # zeros
    src = memoryview(pixels)
    o = 0
    for y in range(height):
        start = y * stride
        raw = bytes(src[start:start + stride])
        if filter_mode == "none":
            ft = 0
        else:
            ft = _choose_filter(raw, prev, bpp, stride)
        rows[o] = ft
        o += 1
        if ft == 0:
            rows[o:o + stride] = raw
        else:
            rows[o:o + stride] = _filtered_bytes(ft, raw, prev, bpp, stride)
        o += stride
        prev = raw

    compressed = zlib.compress(bytes(rows), level)

    out = bytearray(PNG_SIGNATURE)
    out += _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
    # split IDAT into <= 4 MiB pieces: keeps encoders happy and avoids
    # allocating one giant contiguous object twice
    piece = 4 * 1024 * 1024
    for i in range(0, len(compressed), piece):
        out += _chunk(b"IDAT", compressed[i:i + piece])
    out += _chunk(b"IEND", b"")
    return bytes(out)


def _chunk(ctype, body):
    return (struct.pack(">I", len(body)) + ctype + body
            + struct.pack(">I", zlib.crc32(ctype + body) & 0xFFFFFFFF))


# --------------------------------------------------------------------------
# self test
# --------------------------------------------------------------------------

def _mk_png(w, h, bit_depth, colour_type, rows, extra=()):
    """Build a minimal PNG from pre-filtered row data (used by the self test)."""
    out = bytearray(PNG_SIGNATURE)
    out += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, bit_depth,
                                       colour_type, 0, 0, 0))
    for ctype, body in extra:
        out += _chunk(ctype, body)
    out += _chunk(b"IDAT", zlib.compress(b"".join(rows), 6))
    out += _chunk(b"IEND", b"")
    return bytes(out)


def _selftest():
    import time

    # 1. RGBA round trip through encode/decode
    w = h = 64
    px = bytearray(w * h * 4)
    for y in range(h):
        for x in range(w):
            p = (y * w + x) * 4
            px[p] = x * 4
            px[p + 1] = y * 4
            px[p + 2] = (x ^ y) * 4
            px[p + 3] = 255 if (x + y) % 7 else 128
    t0 = time.perf_counter()
    blob = encode_png(w, h, px)
    t1 = time.perf_counter()
    w2, h2, px2 = decode_png(blob)
    t2 = time.perf_counter()
    assert (w2, h2) == (w, h) and bytes(px2) == bytes(px), "RGBA round-trip mismatch"
    assert png_size(blob) == len(blob), "png_size mismatch"
    assert png_info(blob)["colour_type"] == 6
    print("  1. RGBA8 round trip            OK  (%d bytes, enc %.4fs dec %.4fs)"
          % (len(blob), t1 - t0, t2 - t1))

    # 2. every filter type decodes correctly (RGB8, 3x2, bpp=3)
    #    original pixels, then hand-filtered rows using the PNG definitions
    ow, oh = 3, 2
    orig = bytes([10, 20, 30, 40, 50, 60, 70, 80, 90,
                  100, 110, 120, 130, 140, 150, 160, 170, 180])
    bpp = 3
    stride = ow * bpp

    def filt(ft, row, prev):
        out = bytearray(row)
        for i in range(stride):
            a = row[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ft == 1:
                out[i] = (row[i] - a) & 0xFF
            elif ft == 2:
                out[i] = (row[i] - b) & 0xFF
            elif ft == 3:
                out[i] = (row[i] - ((a + b) >> 1)) & 0xFF
            elif ft == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                out[i] = (row[i] - pred) & 0xFF
        return bytes([ft]) + bytes(out)

    prev = bytes(stride)
    for ft in (0, 1, 2, 3, 4):
        rows = []
        prev = bytes(stride)
        for y in range(oh):
            row = orig[y * stride:(y + 1) * stride]
            rows.append(filt(ft, row, prev))
            prev = row
        w3, h3, got = decode_png(_mk_png(ow, oh, 8, 2, rows))
        assert (w3, h3) == (ow, oh), "filter %d: size mismatch" % ft
        want = bytearray()
        for i in range(ow * oh):
            want += bytes([orig[i * 3], orig[i * 3 + 1], orig[i * 3 + 2], 255])
        assert bytes(got) == bytes(want), "filter %d: pixel mismatch" % ft
    print("  2. decode filters None/Sub/Up/Average/Paeth   OK")

    # 3. colour type 0 (grey), 4 (grey+alpha), 3 (palette + tRNS)
    w3, h3, g = decode_png(_mk_png(2, 1, 8, 0, [b"\x00\x07\x09"]))
    assert bytes(g) == bytes([7, 7, 7, 255, 9, 9, 9, 255]), "grey decode"
    w3, h3, g = decode_png(_mk_png(2, 1, 8, 4, [b"\x00\x07\x11\x09\x22"]))
    assert bytes(g) == bytes([7, 7, 7, 0x11, 9, 9, 9, 0x22]), "grey+alpha decode"
    pal = bytes([1, 2, 3, 4, 5, 6])
    w3, h3, g = decode_png(_mk_png(2, 1, 8, 3, [b"\x00\x00\x01"],
                                   [(b"PLTE", pal), (b"tRNS", b"\x80")]))
    # index 0 -> (1,2,3) with alpha 0x80; index 1 -> (4,5,6) opaque
    assert bytes(g) == bytes([1, 2, 3, 0x80, 4, 5, 6, 255]), "palette decode"
    print("  3. colour types 0/4/3 (palette+tRNS)          OK")

    # 4. unsupported variants raise a clear PNGError
    for bit_depth, interlace, why in ((16, 0, "16-bit"), (8, 1, "interlaced")):
        bad = _mk_png(2, 1, bit_depth, 2,
                      [b"\x00" + bytes(2 * (bit_depth // 8) * 3)])
        if interlace:
            # patch the interlace byte inside IHDR
            b = bytearray(bad)
            b[8 + 8 + 12] = 1
            bad = bytes(b)
        try:
            decode_png(bad)
        except PNGError as exc:
            assert why.split("-")[0] in str(exc) or "interlaced" in str(exc), exc
        else:
            raise AssertionError("%s PNG was accepted" % why)
    print("  4. 16-bit / interlaced raise PNGError         OK")

    # 5. png_size stops at IEND even with trailing bytes
    assert png_size(blob + b"TRAILING") == len(blob), "png_size/trailing"
    print("  5. png_size stops exactly at IEND             OK")


if __name__ == "__main__":
    _selftest()
    print("pngio self-test: all checks passed")
