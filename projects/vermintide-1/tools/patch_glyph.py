"""Prototype: swap two glyphs inside every *static* font of a bundle.

A static font resource is recognised by: version == 1, glyph count < 1000 and
strictly ascending code points.  Each glyph record is 32 bytes:

    f32 advance | u32 codepoint | f32 x, y, w, h | f32 offset_x, offset_y

We copy the record of glyph B over glyph A (keeping A's code point), so any
"A" in the UI should be drawn with B's shape.
"""
import struct, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from bundle_tool import read_bundle, write_bundle

FONT_TYPE = struct.pack('<Q', 0x9efe0a916aae7880)  # murmur64a("font")
REC = 32


def static_fonts(data):
    out = []
    i = 0
    while True:
        j = data.find(FONT_TYPE, i)
        if j < 0:
            break
        i = j + 1
        if j + 60 > len(data):
            continue
        if struct.unpack_from('<I', data, j + 16)[0] != 1:
            continue
        count = struct.unpack_from('<I', data, j + 56)[0]
        if not (50 < count < 1000):
            continue
        table = j + 60
        if table + count * REC > len(data):
            continue
        cps = [struct.unpack_from('<I', data, table + k * REC + 4)[0] for k in range(count)]
        if not all(cps[k] < cps[k + 1] for k in range(count - 1)):
            continue
        out.append((j, count, table, cps))
    return out


def swap(data, a=65, b=66):
    n = 0
    for off, count, table, cps in static_fonts(data):
        if a in cps and b in cps:
            ia, ib = cps.index(a), cps.index(b)
            # record = [f32 advance][u32 codepoint][6 floats]; keep the code
            # point, copy only the payload that follows it.
            src = data[table + ib * REC + 8: table + ib * REC + REC]
            data[table + ia * REC + 8: table + ia * REC + REC] = src
            n += 1
    return n


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    data, _ = read_bundle(src)
    data = bytearray(data)
    n = swap(data)
    write_bundle(dst, bytes(data))
    print(f"{os.path.basename(src)}: patched {n} font(s), {len(data)} bytes -> {dst}")
