"""Paint ONE glyph rect inside ONE embedded DDS atlas.

Surgical version of paint_dds.py: only the DDS blob that we verified matches a
font table is touched, and only one glyph rectangle inside it, so a mistake
cannot damage unrelated textures or lighting.

Usage:
  python paint_glyph_rect.py <out-dir> <bundle> <dds_index> <u> <v> <w> <h> [r g b]
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle

MAGIC_DDS = b'DDS '


def find_blobs(d):
    out = []
    i = 0
    while True:
        j = d.find(MAGIC_DDS, i)
        if j < 0:
            break
        i = j + 4
        if j + 128 > len(d):
            continue
        if struct.unpack_from('<I', d, j + 4)[0] != 124:
            continue
        hh = struct.unpack_from('<I', d, j + 12)[0]
        ww = struct.unpack_from('<I', d, j + 16)[0]
        pitch = struct.unpack_from('<I', d, j + 20)[0]
        mips = struct.unpack_from('<I', d, j + 28)[0] or 1
        if not (16 <= ww <= 4096 and 16 <= hh <= 4096):
            continue
        total = 128
        h2, p2 = hh, pitch or ww * 4
        for _ in range(min(mips, 14)):
            total += p2 * h2
            h2 = max(1, h2 // 2)
            p2 = max(4, p2 // 2)
        if j + total > len(d):
            continue
        out.append((j, ww, hh, pitch, total))
    return out


def main(argv):
    if len(argv) < 8:
        print(__doc__)
        return 2
    outdir = argv[1]
    path = argv[2]
    idx = int(argv[3])
    u, v, w, h = (int(x) for x in argv[4:8])
    rgb = tuple(int(x) for x in argv[8:11]) if len(argv) >= 11 else (255, 0, 0)

    raw = open(path, 'rb').read()
    magic = struct.unpack_from('<I', raw, 0)[0]
    data, _ = read_bundle(path)
    buf = bytearray(data)
    blobs = find_blobs(buf)
    if idx >= len(blobs):
        print('only %d blobs, index %d invalid' % (len(blobs), idx))
        return 1
    off, W, H, pitch, total = blobs[idx]
    print('blob %d at 0x%X  %dx%d pitch=%d' % (idx, off, W, H, pitch))
    base = off + 128
    painted = 0
    for y in range(v, min(v + h, H)):
        for x in range(u, min(u + w, W)):
            o = base + y * pitch + x * 4
            buf[o] = rgb[0]
            buf[o + 1] = rgb[1]
            buf[o + 2] = rgb[2]
            painted += 1
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, os.path.basename(path))
    size = write_bundle(dst, bytes(buf), level=1, magic=magic)
    back, _ = read_bundle(dst)
    print('painted %d pixels in rect (%d,%d,%d,%d) rgb=%s -> %s (%d bytes) round-trip=%s'
          % (painted, u, v, w, h, rgb, dst, size,
             'OK' if back == bytes(buf) else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
