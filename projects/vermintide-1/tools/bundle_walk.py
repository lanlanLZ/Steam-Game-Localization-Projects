"""Walk the resources inside a decompressed bundle.

Each resource payload is laid out as

    +0   16 bytes  resource id (two u64 hashes)
    +16  u32       version
    +20  u32       0
    +24  u32       0
    +28  u64       payload size N
    +36  N bytes   payload

If resources are really chained this way, a walk from the correct start offset
ends exactly at the end of the decompressed data.  That is what the start-offset
search below uses as its acceptance test -- and it also tells us whether a
resource may grow (everything after it shifts) or whether some absolute
offsets exist.
"""
import struct
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"


def walk(data, start):
    """Yield (offset, size, version) until the chain breaks. Returns list."""
    out = []
    pos = start
    n = len(data)
    while pos + 36 <= n:
        ver = struct.unpack_from('<I', data, pos + 16)[0]
        z1, z2 = struct.unpack_from('<II', data, pos + 20)
        size = struct.unpack_from('<Q', data, pos + 28)[0]
        if ver > 64 or z1 != 0 or z2 != 0 and False:
            break
        if size == 0 or pos + 36 + size > n:
            break
        out.append((pos, size, ver))
        pos += 36 + size
    return out, pos


def find_start(data):
    n = len(data)
    best = None
    for start in range(0x40, 0x800, 4):
        res, end = walk(data, start)
        if len(res) < 3:
            continue
        score = (abs(end - n), -len(res))
        if best is None or score < best[0]:
            best = (score, start, res, end)
    return best


def main(argv):
    name = argv[1] if len(argv) > 1 else 'ec181385e7000cf1'
    data, _ = read_bundle(os.path.join(G, name))
    n = len(data)
    best = find_start(data)
    if not best:
        print('no consistent resource chain found')
        return 1
    (score, start, res, end), = [best]
    print('%s: %d bytes, chain starts at 0x%X, %d resources, ends at 0x%X (delta %d)'
          % (name, n, start, len(res), end, end - n))
    for off, size, ver in res[:20]:
        idh = data[off:off + 16].hex()
        head = data[off + 36:off + 36 + 24].hex(' ')
        print('  @0x%-8X size=%-9d ver=%d  id=%s  head=%s' % (off, size, ver, idh, head))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
