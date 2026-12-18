"""Paint every embedded DDS font atlas in a bundle solid red (keep alpha).

If the UI text turns red after installing this, the bundle atlas is the one the
engine uploads -> the file-based path is viable and we can extend it with CJK
glyphs.  Pixels are written in place, so the decompressed size never changes.

Usage: python paint_dds.py <out-dir> <bundle> [<bundle> ...]
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle

W, H = 512, 512
MAGIC_DDS = b'DDS '


def find_blobs(d):
    """yield (offset_of_DDS_magic, width, height, payload_bytes)"""
    out = []
    i = 0
    while True:
        j = d.find(MAGIC_DDS, i)
        if j < 0:
            break
        i = j + 4
        if j + 128 > len(d):
            continue
        hdr_size = struct.unpack_from('<I', d, j + 4)[0]
        if hdr_size != 124:
            continue
        hh = struct.unpack_from('<I', d, j + 12)[0]
        ww = struct.unpack_from('<I', d, j + 16)[0]
        pitch = struct.unpack_from('<I', d, j + 20)[0]
        mips = struct.unpack_from('<I', d, j + 28)[0] or 1
        if not (16 <= ww <= 4096 and 16 <= hh <= 4096):
            continue
        if pitch != ww * 4:
            continue          # only handle uncompressed 32bpp
        total = 128
        h2, p2 = hh, pitch
        for _ in range(min(mips, 14)):
            total += p2 * h2
            h2 = max(1, h2 // 2)
            p2 = max(4, p2 // 2)
        if j + total > len(d):
            continue
        out.append((j, ww, hh, total))
    return out


def paint(d, j, w, h):
    """set mip0 RGB to red, keep alpha"""
    base = j + 128
    for y in range(h):
        row = base + y * w * 4
        for x in range(w):
            o = row + x * 4
            d[o] = 255
            d[o + 1] = 0
            d[o + 2] = 0


def main(argv):
    outdir = argv[1]
    files = argv[2:]
    os.makedirs(outdir, exist_ok=True)
    for path in files:
        raw = open(path, 'rb').read()
        magic = struct.unpack_from('<I', raw, 0)[0]
        data, _ = read_bundle(path)
        buf = bytearray(data)
        blobs = find_blobs(buf)
        n = 0
        for j, w, h, total in blobs:
            paint(buf, j, w, h)
            n += 1
        if n == 0:
            print('%-30s no dds atlases' % os.path.basename(path))
            continue
        dst = os.path.join(outdir, os.path.basename(path))
        size = write_bundle(dst, bytes(buf), level=1, magic=magic)
        back, _ = read_bundle(dst)
        print('%-30s painted %d atlas(es) -> %s (%d bytes) round-trip=%s'
              % (os.path.basename(path), n, dst, size,
                 'OK' if back == bytes(buf) else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
