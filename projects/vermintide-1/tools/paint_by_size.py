"""Paint embedded DDS atlases by size, one colour per size.

Only blobs whose dimensions match a font atlas size present in the same bundle
are touched, and each size gets its own colour, so the rendered text colour
identifies which font size the UI actually uses.

  256x256  -> red     (14px font)
  512x256  -> green   (28px font)
  512x512  -> blue    (32px / 42px fonts)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle
from font_scan import fonts_in
from paint_glyph_rect import find_blobs

COLORS = {
    '256x256': (255, 0, 0),
    '512x256': (0, 255, 0),
    '512x512': (0, 0, 255),
}


def main(argv):
    outdir = argv[1]
    files = argv[2:]
    os.makedirs(outdir, exist_ok=True)
    for path in files:
        raw = open(path, 'rb').read()
        magic = struct.unpack_from('<I', raw, 0)[0]
        data, _ = read_bundle(path)
        buf = bytearray(data)
        sizes = set('%dx%d' % (int(i['atlas'][0]), int(i['atlas'][1]))
                    for _, i in fonts_in(data))
        painted = []
        for off, W, H, pitch, total in find_blobs(buf):
            key = '%dx%d' % (W, H)
            if key not in sizes or key not in COLORS:
                continue
            r, g, b = COLORS[key]
            base = off + 128
            for y in range(H):
                base_y = base + y * pitch
                for x in range(W):
                    o = base_y + x * 4
                    buf[o] = r
                    buf[o + 1] = g
                    buf[o + 2] = b
            painted.append(key)
        if not painted:
            print('%-26s nothing matched' % os.path.basename(path))
            continue
        dst = os.path.join(outdir, os.path.basename(path))
        size = write_bundle(dst, bytes(buf), level=1, magic=magic)
        back, _ = read_bundle(dst)
        print('%-26s painted %s -> %s (%d bytes) round-trip=%s'
              % (os.path.basename(path), ','.join(painted), dst, size,
                 'OK' if back == bytes(buf) else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
