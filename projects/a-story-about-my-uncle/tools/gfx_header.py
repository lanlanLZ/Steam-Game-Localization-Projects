# -*- coding: utf-8 -*-
"""Parse the GFX/SWF movie header to find where the tag stream starts."""


def bits_reader(d, bitpos):
    def read(n):
        nonlocal bitpos
        v = 0
        for _ in range(n):
            byte = d[bitpos >> 3]
            v = (v << 1) | ((byte >> (7 - (bitpos & 7))) & 1)
            bitpos += 1
        return v
    return read


def tag_start(d):
    """Return byte offset of the first tag."""
    magic = d[:3]
    assert magic in (b'FWS', b'CWS', b'ZWS', b'GFX', b'CFX', b'ZFX'), magic
    ver = d[3]
    length = int.from_bytes(d[4:8], 'little')
    pos = 8
    if magic[:1] in (b'C', b'Z'):
        return None  # compressed: not handled here
    # RECT: 5-bit nbits then 4*nbits bits
    br = bits_reader(d, pos * 8)
    nbits = br(5)
    for _ in range(4):
        br(nbits)
    # frame rate (16 bits split 8.8) + frame count (16 bits), byte aligned
    bitpos = pos * 8 + 5 + 4 * nbits
    pos = (bitpos + 7) // 8 + 4
    # GFX version 21 adds a u32 after frame count (observed: 0x00 0x00 0x00 0x00)
    if ver >= 21:
        pos += 4
    return pos, length, ver


def _walk_from(d, start):
    o, tags = start, []
    while o + 2 <= len(d):
        u = d[o] | (d[o + 1] << 8)
        code, ln, hdr = u >> 6, u & 0x3F, 2
        if ln == 0x3F:
            ln = int.from_bytes(d[o + 2:o + 6], 'little')
            hdr = 6
        tags.append((o, code, ln, hdr))
        o += hdr + ln
        if code == 0:
            break
    return tags


def walk(d):
    # the GFX header length varies between movies (13 for fonts_en, 21 for
    # asamu_mainmenu), so locate the tag chain that ends exactly at EOF.
    best = None
    for start in range(9, 32):
        tags = _walk_from(d, start)
        if tags and tags[-1][1] == 0 and tags[-1][0] + 2 == len(d):
            if best is None or len(tags) > len(best[1]):
                best = (start, tags)
    if best:
        return best
    st = tag_start(d)
    if not st:
        return None, []
    o, limit = st[0], st[1]
    tags = []
    while o + 2 <= limit:
        u = d[o] | (d[o + 1] << 8)
        code, ln, hdr = u >> 6, u & 0x3F, 2
        if ln == 0x3F:
            ln = int.from_bytes(d[o + 2:o + 6], 'little')
            hdr = 6
        tags.append((o, code, ln, hdr))
        o += hdr + ln
        if code == 0:
            break
    return st, tags


if __name__ == '__main__':
    import sys
    d = open(sys.argv[1], 'rb').read()
    st, tags = walk(d)
    print('header', st, 'tags', len(tags), 'last', tags[-1] if tags else None)
    from collections import Counter
    print(sorted(Counter(t[1] for t in tags).items()))


def enc_tag(code, payload):
    import struct
    if len(payload) < 0x3F:
        return struct.pack('<H', (code << 6) | len(payload)) + payload
    return struct.pack('<HI', (code << 6) | 0x3F, len(payload)) + payload
