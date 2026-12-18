"""Paint the 'A' glyph rect of every DDS atlas whose size matches a font table.

The previous test only touched the 32px atlas, but the settings rows are small
text.  This paints the 'A' rect for each atlas size using the A rect of the
font table that owns that atlas size, so any live font shows a red A.

Only a few hundred pixels per atlas are touched.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle
from font_scan import fonts_in
from paint_glyph_rect import find_blobs

MAGIC_DDS = b'DDS '


def tables_by_size(data):
    """{'WxH': {cp: (u,v,w,h)}} from the font resources in the bundle"""
    out = {}
    for foff, info in fonts_in(data):
        key = '%dx%d' % (int(info['atlas'][0]), int(info['atlas'][1]))
        recs = {}
        for i in range(info['count']):
            o = foff + 48 + i * 32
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
        buf = bytearray(data)
        tabs = tables_by_size(data)
        painted = 0
        for off, W, H, pitch, total in find_blobs(buf):
            key = '%dx%d' % (W, H)
            if key not in tabs:
                continue
            base = off + 128
            for recs in tabs[key]:
                if 65 not in recs:
                    continue
                u, v, w, h = [int(x) for x in recs[65]]
                if u < 0 or v < 0 or u + w > W or v + h > H or w <= 0 or h <= 0:
                    continue
                for y in range(v, v + h):
                    row = base + y * pitch
                    for x in range(u, u + w):
                        o = row + x * 4
                        buf[o] = 255
                        buf[o + 1] = 0
                        buf[o + 2] = 0
                painted += 1
        if painted == 0:
            print('%-26s nothing matched' % os.path.basename(path))
            continue
        dst = os.path.join(outdir, os.path.basename(path))
        size = write_bundle(dst, bytes(buf), level=1, magic=magic)
        back, _ = read_bundle(dst)
        print('%-26s painted A in %d atlas glyph(s) -> %s (%d bytes) round-trip=%s'
              % (os.path.basename(path), painted, dst, size,
                 'OK' if back == bytes(buf) else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
