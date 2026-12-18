"""Shift every glyph's U coordinate in a version-2 font resource.

A valid differential probe: unlike font_size (metadata), the glyph rect drives
the UVs and quad sizes, so a shift must corrupt the rendered text -- if the
engine reads this resource at all.

Only glyphs that stay inside the atlas are shifted, so nothing samples
out of bounds.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle
from swap_font_names import mur
from mark_font_size import find_font


def shift_glyphs(buf, name, shift):
    """Add `shift` to u for every glyph of the named font. Returns count."""
    want = mur(name)
    tpat = struct.pack('<Q', mur('font'))
    i = 0
    moved = 0
    while True:
        j = buf.find(tpat, i)
        if j < 0:
            break
        i = j + 1
        if j + 80 > len(buf):
            continue
        if struct.unpack_from('<Q', buf, j + 8)[0] != want:
            continue
        ver = struct.unpack_from('<I', buf, j + 16)[0]
        if ver != 2:
            continue
        fs, line, asc, aw, ah = struct.unpack_from('<5f', buf, j + 48)
        count = struct.unpack_from('<I', buf, j + 68)[0]
        if not (0 < count < 200000 and j + 76 + count * 32 <= len(buf)):
            continue
        for k in range(count):
            o = j + 76 + k * 32
            cp = struct.unpack_from('<I', buf, o)[0]
            if cp == 0:
                continue
            u, v, w, h = struct.unpack_from('<4f', buf, o + 4)
            if w <= 0 or h <= 0:
                continue
            if u + w + shift > aw:
                continue
            struct.pack_into('<f', buf, o + 4, u + shift)
            moved += 1
        print('  font @0x%X: %.0fpx atlas=%dx%d glyphs=%d shifted=%d'
              % (j, fs, aw, ah, count, moved))
        break
    return moved


def main(argv):
    if len(argv) < 5:
        print(__doc__)
        print('usage: shift_glyph_u.py <out> <bundle> <font-name> <shift>')
        return 2
    out, path, name, shift = argv[1], argv[2], argv[3], float(argv[4])
    raw = open(path, 'rb').read()
    magic = struct.unpack_from('<I', raw, 0)[0]
    data, _ = read_bundle(path)
    buf = bytearray(data)
    n = shift_glyphs(buf, name, shift)
    if n == 0:
        print('  no glyphs shifted for %s' % name)
        return 1
    diffs = sum(1 for i in range(len(data)) if data[i] != buf[i])
    print('  changed bytes: %d' % diffs)
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, os.path.basename(path))
    size = write_bundle(dst, bytes(buf), level=1, magic=magic)
    back, _ = read_bundle(dst)
    print('  -> %s (%d bytes) round-trip=%s'
          % (dst, size, 'OK' if back == bytes(buf) else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
