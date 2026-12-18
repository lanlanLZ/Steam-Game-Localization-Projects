"""Shift glyph rectangles of a named font resource, supporting both layouts.

Why: the UI's font name is "materials/fonts/gw_body_32", but that resource is
duplicated across several packages including patch bundles, and patch bundles
win.  Earlier attempts edited only three main bundles, which explains why the
rendered text never changed.  This edits whatever copy a given file holds.

Layouts (both seen in this game):
  v1: +16 version=1, +20 f32 font_size, +40 u32 count, table at +44 or +48
  v2: +16 version=2, +48 f32 font_size, +68 u32 count, table at +76
Records are 32 bytes: u32 codepoint + 7 x f32 (u, v, w, h, offx, offy, advance).

Usage:
    python patch_font_rects.py <outdir> <bundle> <font-name> <shift> [<font2> ...]
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle
from swap_font_names import mur


def candidates(data, want):
    """Yield (record_offset, version, count, atlas_w, atlas_h, table) """
    tpat = struct.pack('<Q', mur('font'))
    i = 0
    while True:
        j = data.find(tpat, i)
        if j < 0:
            return
        i = j + 1
        if j + 80 > len(data):
            continue
        if struct.unpack_from('<Q', data, j + 8)[0] != want:
            continue
        ver = struct.unpack_from('<I', data, j + 16)[0]
        if ver == 1:
            fs, line, asc, aw, ah = struct.unpack_from('<5f', data, j + 20)
            count = struct.unpack_from('<I', data, j + 40)[0]
            for table in (j + 44, j + 48):
                if 0 < count < 200000 and table + count * 32 <= len(data):
                    yield j, ver, count, aw, ah, table
        elif ver == 2:
            fs, line, asc, aw, ah = struct.unpack_from('<5f', data, j + 48)
            count = struct.unpack_from('<I', data, j + 68)[0]
            table = j + 76
            if 0 < count < 200000 and table + count * 32 <= len(data):
                yield j, ver, count, aw, ah, table


def sanity(data, table, count):
    """The first records must have small ascending codepoints."""
    prev = -1
    first = struct.unpack_from('<I', data, table)[0]
    start = 1 if first == 0xFFFFFFFF else 0
    if start == 0 and first > 0x40:
        return False
    for i in range(start, min(count, 6)):
        cp = struct.unpack_from('<I', data, table + i * 32)[0]
        if start == 0 and i == 0:
            if cp > 0x40:
                return False
        elif cp <= prev:
            return False
        prev = cp
    return True


def shift_font(buf, data, name, delta):
    want = mur('materials/fonts/' + name)
    moved = 0
    for off, ver, count, aw, ah, table in candidates(data, want):
        if not sanity(data, table, count):
            continue
        for k in range(count):
            o = table + k * 32
            cp = struct.unpack_from('<I', data, o)[0]
            if cp == 0:
                continue
            u, v, w, h = struct.unpack_from('<4f', data, o + 4)
            if w <= 0 or h <= 0:
                continue
            if u + w + delta > aw:
                continue
            struct.pack_into('<f', buf, o + 4, u + delta)
            moved += 1
        print('    %-14s v%d %.0fpx atlas=%dx%d glyphs=%d shifted=%d'
              % (name, ver, struct.unpack_from('<f', data, off + (20 if ver == 1 else 48))[0],
                 aw, ah, count, moved))
        break
    return moved


def main(argv):
    if len(argv) < 5:
        print(__doc__)
        return 2
    outdir, path, delta = argv[1], argv[2], float(argv[3])
    names = argv[4:]
    raw = open(path, 'rb').read()
    magic = struct.unpack_from('<I', raw, 0)[0]
    data, _ = read_bundle(path)
    buf = bytearray(data)
    total = 0
    for n in names:
        total += shift_font(buf, data, n, delta)
    if total == 0:
        print('  %s: no matching font shifted' % os.path.basename(path))
        return 1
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
