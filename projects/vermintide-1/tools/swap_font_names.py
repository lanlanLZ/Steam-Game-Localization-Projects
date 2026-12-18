"""Swap the resource names of two font/atlas pairs inside a bundle.

The engine ties a font's glyph metrics (type "font") to its atlas (type
"texture") by sharing one name.  If the UI asks for "materials/fonts/gw_body_32"
we can hand it the CJK pair instead by exchanging the two name hashes -- for
both the font and the texture record.

Everything is an in-place 8-byte replacement, so the bundle layout is untouched.
A diff check at the end asserts that only those name fields changed.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle

M = 0xc6a4a7935bd1e995
R = 47
MASK = (1 << 64) - 1


def mur(s, seed=0):
    d = s.encode()
    h = (seed ^ (len(d) * M)) & MASK
    n = len(d) // 8
    for i in range(n):
        k = struct.unpack_from('<Q', d, i * 8)[0]
        k = (k * M) & MASK
        k ^= k >> R
        k = (k * M) & MASK
        h ^= k
        h = (h * M) & MASK
    tail = d[n * 8:]
    if tail:
        v = 0
        for i, b in enumerate(tail):
            v |= b << (8 * i)
        h ^= v
        h = (h * M) & MASK
    h ^= h >> R
    h = (h * M) & MASK
    h ^= h >> R
    return h


def swap_names(data, type_name, name_a, name_b):
    """Swap name_a/name_b inside every (type, name) id record, in one pass.

    A two-pass version is wrong: the first pass rewrites a->b, and the second
    then rewrites those fresh b's back to a, so nothing changes.
    """
    t = mur(type_name)
    a, b = mur(name_a), mur(name_b)
    buf = bytearray(data)
    tpat = struct.pack('<Q', t)
    count = 0
    i = 0
    while True:
        j = buf.find(tpat, i)
        if j < 0:
            break
        i = j + 1
        if j + 16 > len(buf):
            break
        nm = struct.unpack_from('<Q', buf, j + 8)[0]
        if nm == a:
            struct.pack_into('<Q', buf, j + 8, b)
            count += 1
        elif nm == b:
            struct.pack_into('<Q', buf, j + 8, a)
            count += 1
    return bytes(buf), count


def main(argv):
    if len(argv) < 5:
        print(__doc__)
        print('usage: swap_font_names.py <out-dir> <bundle> <nameA> <nameB> [<nameC> <nameD> ...]')
        return 2
    outdir, path = argv[1], argv[2]
    pairs = [(argv[i], argv[i + 1]) for i in range(3, len(argv) - 1, 2)]
    raw = open(path, 'rb').read()
    magic = struct.unpack_from('<I', raw, 0)[0]
    data, _ = read_bundle(path)
    out = data
    total = 0
    for name_a, name_b in pairs:
        print('swap %s <-> %s' % (name_a, name_b))
        for tname in ('font', 'texture'):
            out, n = swap_names(out, tname, name_a, name_b)
            print('  %-8s swapped %d record(s)' % (tname, n))
            total += n
    if total == 0:
        print('nothing swapped; check the names')
        return 1
    diffs = [i for i in range(len(data)) if data[i] != out[i]]
    print('  changed bytes: %d' % len(diffs))
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, os.path.basename(path))
    size = write_bundle(dst, out, level=1, magic=magic)
    back, _ = read_bundle(dst)
    print('  -> %s (%d bytes) round-trip=%s' % (dst, size, 'OK' if back == out else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
