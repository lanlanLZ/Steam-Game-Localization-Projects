"""Mutate glyph records inside Vermintide font resources, in place.

Only 4-byte floats change, so the decompressed bundle keeps its exact length
and every absolute offset inside it stays valid.  That is what makes this
safe to repack with bundle_tool.write_bundle.

Operations:
    swap   -- exchange the metric block of two codepoints (e.g. 65 'A' <-> 66 'B')
    blank  -- point one codepoint at a 1x1 source rect so it draws nothing

Usage:
    python font_patch.py swap --a 65 --b 66 --out <stage-dir> <bundle> [<bundle> ...]
    python font_patch.py blank --a 65 --out <stage-dir> <bundle> [...]
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle
from font_scan import fonts_in

HEADER = 48
STRIDE = 32


def glyph_offset(data, font_off, cp, count):
    table = font_off + HEADER
    for i in range(count):
        if struct.unpack_from('<I', data, table + i * STRIDE)[0] == cp:
            return table + i * STRIDE
    return None


def mutate(data, op, a, b=None):
    data = bytearray(data)
    changed = []
    for foff, info in fonts_in(data):
        count = info['count']
        oa = glyph_offset(data, foff, a, count)
        if oa is None:
            continue
        if op == 'swap':
            ob = glyph_offset(data, foff, b, count)
            if ob is None:
                continue
            fa = bytes(data[oa + 4:oa + STRIDE])
            fb = bytes(data[ob + 4:ob + STRIDE])
            data[oa + 4:oa + STRIDE] = fb
            data[ob + 4:ob + STRIDE] = fa
            changed.append(('swap', foff, a, b))
        elif op == 'blank':
            # u=0, v=0, w=1, h=1, offset 0, advance kept
            adv = struct.unpack_from('<f', data, oa + 28)[0]
            struct.pack_into('<7f', data, oa + 4, 0.0, 0.0, 1.0, 1.0, 0.0, 0.0, adv)
            changed.append(('blank', foff, a, None))
    return bytes(data), changed


def main(argv):
    if len(argv) < 6:
        print(__doc__)
        return 2
    op = argv[1]
    opts = {}
    files = []
    i = 2
    while i < len(argv):
        if argv[i] == '--out':
            opts['out'] = argv[i + 1]; i += 2
        elif argv[i] == '--level':
            opts['level'] = int(argv[i + 1]); i += 2
        elif argv[i] == '--a':
            opts['a'] = int(argv[i + 1], 0); i += 2
        elif argv[i] == '--b':
            opts['b'] = int(argv[i + 1], 0); i += 2
        else:
            files.append(argv[i]); i += 1
    outdir = opts['out']
    os.makedirs(outdir, exist_ok=True)
    total = 0
    for path in files:
        data, _ = read_bundle(path)
        new, changed = mutate(data, op, opts['a'], opts.get('b'))
        if not changed:
            print('%-26s no matching glyph, skipped' % os.path.basename(path))
            continue
        dst = os.path.join(outdir, os.path.basename(path))
        size = write_bundle(dst, new, level=opts.get('level', 6))
        again, _ = read_bundle(dst)
        assert len(again) == len(data), 'decompressed size changed!'
        print('%-26s %d font(s) patched -> %s (%d bytes, was %d)'
              % (os.path.basename(path), len(changed), dst, size,
                 os.path.getsize(path)))
        total += len(changed)
    print('\ntotal font resources patched: %d' % total)
    return 0 if total else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
