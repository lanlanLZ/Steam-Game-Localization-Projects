"""Write a marker value into a font resource's font_size field.

Used as a differential probe: give the same font name a different size in each
bundle that contains it, then see which size the running game displays.  That
tells us which bundle is authoritative -- without guessing.

Only 4 bytes change (one f32).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle
from swap_font_names import mur

TYPE_FONT = mur('font')


def find_font(data, name):
    """Return (offset, version) of the font resource with this name, or None."""
    want = mur(name)
    tpat = struct.pack('<Q', TYPE_FONT)
    i = 0
    while True:
        j = data.find(tpat, i)
        if j < 0:
            return None
        i = j + 1
        if j + 80 > len(data):
            continue
        if struct.unpack_from('<Q', data, j + 8)[0] != want:
            continue
        ver = struct.unpack_from('<I', data, j + 16)[0]
        if ver not in (1, 2):
            continue
        # sanity: plausible font metrics
        off = j + 20 if ver == 1 else j + 48
        fs = struct.unpack_from('<f', data, off)[0]
        if 4 <= fs <= 200:
            return j, ver, off


def main(argv):
    if len(argv) < 5:
        print(__doc__)
        print('usage: mark_font_size.py <out-dir> <bundle> <name> <new-size-f32>')
        return 2
    outdir, path, name, new_size = argv[1], argv[2], argv[3], float(argv[4])
    raw = open(path, 'rb').read()
    magic = struct.unpack_from('<I', raw, 0)[0]
    data, _ = read_bundle(path)
    buf = bytearray(data)
    hit = find_font(data, name)
    if not hit:
        print('font %s not found in %s' % (name, os.path.basename(path)))
        return 1
    off, ver, size_off = hit
    old = struct.unpack_from('<f', buf, size_off)[0]
    struct.pack_into('<f', buf, size_off, new_size)
    print('  %-22s %s v%d @0x%X  font_size %.1f -> %.1f'
          % (os.path.basename(path), name, ver, off, old, new_size))
    diffs = sum(1 for i in range(len(data)) if data[i] != buf[i])
    print('  changed bytes: %d' % diffs)
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, os.path.basename(path))
    size = write_bundle(dst, bytes(buf), level=1, magic=magic)
    back, _ = read_bundle(dst)
    print('  -> %s (%d bytes) round-trip=%s'
          % (dst, size, 'OK' if back == bytes(buf) else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
