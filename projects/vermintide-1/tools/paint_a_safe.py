"""Safely paint one glyph rect into every genuine DDS font atlas in a bundle.

Hard-won constraints, each one added after breaking something:

1. A candidate blob only counts if its header is fully consistent:
       magic 'DDS ', dwSize == 124, pitch == width * 4 (32bpp uncompressed),
       mip count 1..14, and the computed payload fits inside the bundle.
   (A crash came from "plausible" fake DDS blocks with pitch 16384/65536.)
2. Only glyph rectangles are painted, never whole atlases.
3. After painting, the diff against the original is computed and every changed
   byte must fall inside a painted rectangle, otherwise the build is aborted.

Usage: python paint_a_safe.py <out-dir> <bundle> [<bundle> ...]
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle
from font_parse_both import fonts_in

MAGIC_DDS = b'DDS '


def find_blobs(d):
    out = []
    i = 0
    n = len(d)
    while True:
        j = d.find(MAGIC_DDS, i)
        if j < 0:
            break
        i = j + 4
        if j + 128 > n:
            continue
        if struct.unpack_from('<I', d, j + 4)[0] != 124:
            continue
        hh = struct.unpack_from('<I', d, j + 12)[0]
        ww = struct.unpack_from('<I', d, j + 16)[0]
        pitch = struct.unpack_from('<I', d, j + 20)[0]
        mips = struct.unpack_from('<I', d, j + 28)[0] or 1
        if not (16 <= ww <= 4096 and 16 <= hh <= 4096):
            continue
        if pitch != ww * 4:            # 32bpp uncompressed only
            continue
        if not (1 <= mips <= 14):
            continue
        total = 128
        h2, p2 = hh, pitch
        for _ in range(mips):
            total += p2 * h2
            h2 = max(1, h2 // 2)
            p2 = max(4, p2 // 2)
        if j + total > n:
            continue
        out.append((j, ww, hh, pitch, total))
    return out


def tables_by_size(data):
    out = {}
    for info in fonts_in(data):
        key = '%dx%d' % (int(info['atlas'][0]), int(info['atlas'][1]))
        recs = {}
        for i in range(info['count']):
            o = info['table'] + i * 32
            recs[struct.unpack_from('<I', data, o)[0]] = struct.unpack_from('<4f', data, o + 4)
        out.setdefault(key, []).append(recs)
    return out


def main(argv):
    outdir = argv[1]
    files = argv[2:]
    os.makedirs(outdir, exist_ok=True)
    for path in files:
        raw = open(path, 'rb').read()
        magic = struct.unpack_from('<I', raw, 0)[0]
        data, _ = read_bundle(path)
        orig = bytes(data)
        buf = bytearray(data)
        tabs = tables_by_size(orig)
        painted_ranges = []
        blobs = find_blobs(buf)
        for off, W, H, pitch, total in blobs:
            key = '%dx%d' % (W, H)
            if key not in tabs:
                continue
            base = off + 128
            for recs in tabs[key]:
                if 65 not in recs:
                    continue
                u, v, w, h = [int(x) for x in recs[65]]
                if u < 0 or v < 0 or w <= 0 or h <= 0 or u + w > W or v + h > H:
                    continue
                for y in range(v, v + h):
                    row = base + y * pitch + u * 4
                    painted_ranges.append((row, row + w * 4))
                    for x in range(w):
                        o = row + x * 4
                        buf[o] = 255
                        buf[o + 1] = 0
                        buf[o + 2] = 0
        if not painted_ranges:
            print('%-26s no matching glyph, skipped' % os.path.basename(path))
            continue
        painted_ranges.sort()
        # safety net: every changed byte must be inside a painted range
        bad = 0
        for i in range(len(orig)):
            if orig[i] != buf[i]:
                ok = any(s <= i < e for s, e in painted_ranges)
                if not ok:
                    bad += 1
        if bad:
            print('%-26s ABORT: %d changed bytes outside painted rects'
                  % (os.path.basename(path), bad))
            continue
        dst = os.path.join(outdir, os.path.basename(path))
        size = write_bundle(dst, bytes(buf), level=1, magic=magic)
        back, _ = read_bundle(dst)
        print('%-26s blobs=%d painted rects=%d -> %s (%d bytes) round-trip=%s'
              % (os.path.basename(path), len(blobs), len(painted_ranges), dst, size,
                 'OK' if back == bytes(buf) else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
