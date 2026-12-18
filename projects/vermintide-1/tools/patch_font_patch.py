"""Patch A->B inside the big font resources that live in a bundle patch file."""
import struct, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from bundle_tool import read_bundle, write_bundle

FONT = struct.pack('<Q', 0x9efe0a916aae7880)
REC = 36


def find_tables(data):
    """Return (table_offset, count) for each big font resource."""
    res = []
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
        if not (500 < count < 20000):
            continue
        # locate the record whose codepoint is 32: expect 32,33,34 at stride 36
        start = None
        for t in range(j + 56, min(j + 200, len(data) - 4 * REC)):
            if struct.unpack_from('<I', data, t)[0] != 32:
                continue
            if (struct.unpack_from('<I', data, t + REC)[0] == 33 and
                    struct.unpack_from('<I', data, t + 2 * REC)[0] == 34):
                start = t
                break
        if start is None:
            continue
        res.append((j, count, start))
    return res


def patch(data, a=65, b=66):
    n = 0
    for off, count, table in find_tables(data):
        ia = table + (a - 32) * REC
        ib = table + (b - 32) * REC
        if ia + REC > len(data) or ib + REC > len(data):
            continue
        if struct.unpack_from('<I', data, ia)[0] != a or struct.unpack_from('<I', data, ib)[0] != b:
            continue
        data[ia + 4: ia + REC] = data[ib + 4: ib + REC]
        n += 1
    return n


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    data, raw = read_bundle(src)
    magic = struct.unpack_from('<I', raw, 0)[0]
    data = bytearray(data)
    n = patch(data)
    write_bundle(dst, bytes(data), magic=magic)
    print(f"patched {n} big font(s) in {os.path.basename(src)} (magic {magic:#x})")
