"""Generic prototype patcher.

1. every font resource in a bundle: copy glyph B's payload onto glyph A
2. the strings bundle: PLAY -> PLAZ (same length) as a "are edits loaded?" marker
"""
import struct, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from bundle_tool import read_bundle, write_bundle

FONT = struct.pack('<Q', 0x9efe0a916aae7880)


def find_tables(data):
    """Yield (table_offset, count, stride) for font resources."""
    i = 0
    while True:
        j = data.find(FONT, i)
        if j < 0:
            break
        i = j + 1
        if j + 64 > len(data):
            continue
        if struct.unpack_from('<I', data, j + 16)[0] != 1:
            continue
        count = struct.unpack_from('<I', data, j + 56)[0]
        if not (30 < count < 30000):
            continue
        start = stride = None
        for t in range(j + 56, min(j + 240, len(data))):
            if struct.unpack_from('<I', data, t)[0] != 32:
                continue
            for s in (28, 32, 36, 40, 44):
                if (t + 2 * s + 4 <= len(data)
                        and struct.unpack_from('<I', data, t + s)[0] == 33
                        and struct.unpack_from('<I', data, t + 2 * s)[0] == 34):
                    start, stride = t, s
                    break
            if start:
                break
        if start:
            yield start, count, stride


def patch_fonts(data, a=65, b=66):
    n = 0
    for table, count, stride in find_tables(data):
        ia = table + (a - 32) * stride
        ib = table + (b - 32) * stride
        if ib + stride > len(data):
            continue
        if struct.unpack_from('<I', data, ia)[0] != a or struct.unpack_from('<I', data, ib)[0] != b:
            continue
        data[ia + 4: ia + stride] = data[ib + 4: ib + stride]
        n += 1
    return n


def patch_strings(data):
    n = data.count(b'PLAY\x00')
    if n:
        data[:] = data.replace(b'PLAY\x00', b'PLAZ\x00')
    return n


if __name__ == "__main__":
    src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    data, raw = read_bundle(src)
    magic = struct.unpack_from('<I', raw, 0)[0]
    data = bytearray(data)
    if mode == "font":
        n = patch_fonts(data)
        print(f"{os.path.basename(src)}: patched {n} font(s)")
    else:
        n = patch_strings(data)
        print(f"{os.path.basename(src)}: replaced {n} PLAY string(s)")
    write_bundle(dst, bytes(data), magic=magic)
