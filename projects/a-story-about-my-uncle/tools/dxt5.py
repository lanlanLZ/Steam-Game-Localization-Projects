# -*- coding: utf-8 -*-
"""Minimal DXT5 (BC3) encoder for single-channel alpha pages.

Layout of a 16-byte BC3 block:
  alpha: a0, a1, 48-bit index (8 entries, 3 bits each)
  color: c0, c1 (565), 32-bit index -- any opaque colour is fine for a
         font page stored as PF_DXT5 but sampled only through the alpha
         channel, so we emit plain white.
"""
import struct


def _dxt5_alpha_block(vals):
    a0, a1 = max(vals), min(vals)
    if a0 == a1:
        return struct.pack('<BB', a0, a1) + bytes(6)
    lut = [a0, a1] + [((7 - k) * a0 + k * a1) // 7 for k in range(1, 7)]
    bits = 0
    for j, v in enumerate(vals):
        best, bd = 0, 999
        for jj, lv in enumerate(lut):
            d = abs(v - lv)
            if d < bd:
                bd, best = d, jj
        bits |= best << (3 * j)
    return struct.pack('<BB', a0, a1) + bits.to_bytes(6, 'little')


def dxt5_encode(alpha, w, h):
    out = bytearray()
    white = struct.pack('<HH', 0xFFFF, 0xFFFF) + bytes(4)
    for by in range(h // 4):
        for bx in range(w // 4):
            vals = []
            for yy in range(4):
                row = (by * 4 + yy) * w + bx * 4
                vals.extend(alpha[row:row + 4])
            out += _dxt5_alpha_block(vals)
            out += white
    return bytes(out)


def _expand_alpha(a0, a1):
    if a0 > a1:
        codes = [a0, a1] + [((7 - k) * a0 + k * a1) // 7 for k in range(1, 7)]
    else:
        codes = [a0, a1] + [((5 - k) * a0 + k * a1) // 5 for k in range(1, 5)] + [0, 255]
    return codes


def dxt5_decode_alpha(alpha_bytes, w, h):
    """Return a bytearray(w*h) of alpha values from BC3 blocks."""
    out = bytearray(w * h)
    pos = 0
    for by in range(h // 4):
        for bx in range(w // 4):
            a0, a1 = alpha_bytes[pos], alpha_bytes[pos + 1]
            bits = int.from_bytes(alpha_bytes[pos + 2:pos + 8], 'little')
            codes = _expand_alpha(a0, a1)
            for j in range(16):
                v = codes[(bits >> (3 * j)) & 7]
                y = by * 4 + j // 4
                x = bx * 4 + j % 4
                out[y * w + x] = v
            pos += 16
    return out


def write_bmp(path, gray, w, h, scale=2):
    """Write an 8-bit grayscale bytearray as a 24-bit BMP (scaled up)."""
    W, H = w * scale, h * scale
    rows = []
    for y in range(H - 1, -1, -1):
        y0 = y // scale
        row = bytearray()
        for x in range(W):
            v = gray[y0 * w + x // scale]
            row += bytes((v, v, v))
        pad = (4 - len(row) % 4) % 4
        rows.append(row + b'\0' * pad)
    pixels = b''.join(rows)
    hdr = struct.pack('<2sIHHI', b'BM', 54 + len(pixels), 0, 0, 54)
    info = struct.pack('<IiiHHIIiiII', 40, W, H, 1, 24, 0, len(pixels), 2835, 2835, 0, 0)
    with open(path, 'wb') as f:
        f.write(hdr + info + pixels)


def write_png_gray(path, gray, w, h, scale=2):
    """Minimal 8-bit grayscale PNG writer (no external deps)."""
    import zlib
    W, H = w * scale, h * scale
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        y0 = y // scale
        row = gray[y0 * w:(y0 + 1) * w]
        if scale == 1:
            raw += bytes(row)
        else:
            for v in row:
                raw += bytes((v,)) * scale

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')
        f.write(chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 0, 0, 0, 0)))
        f.write(chunk(b'IDAT', zlib.compress(bytes(raw), 6)))
        f.write(chunk(b'IEND', b''))
