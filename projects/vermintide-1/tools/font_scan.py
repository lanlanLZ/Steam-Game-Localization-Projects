"""Locate every font resource inside the bundles of Vermintide 1.

Font resource layout (verified against bundle 33c9b8d393acaf70):

    +0   u32   version = 1
    +4   u32   0
    +8   u32   0
    +12  u64   data_size
    +20  f32   font_size
    +24  f32   line_height
    +28  f32   ascent
    +32  f32   atlas_width
    +36  f32   atlas_height
    +40  u32   glyph_count
    +44  u32   (padding / unused)
    +48  glyph table: glyph_count records of 32 bytes
              u32 codepoint + 7 x f32

The old project notes used +44 as the table base, which shifts every record by
4 bytes (i.e. reads the previous record's last float as the codepoint) -- that
is why the earlier A->B experiment changed nothing.

Usage:  python font_scan.py [--patches] [--all]
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle

BUNDLE_DIR = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"

FONT_BUNDLES = [
    '33c9b8d393acaf70',   # foundation/resource_packages/boot
    'ab6453ed0d177bce',   # resource_packages/title_screen
    'ec181385e7000cf1',   # resource_packages/menu
    'eccb737d1b0361b7',   # resource_packages/post_localization_boot
    '627688d5f382d16a',   # unknown, 598 MB
    '9e13b2414b41b842',   # unknown, 7.5 MB
    'f9818e292d7614a9',   # unknown, 100 MB
]

HEADER = 48
STRIDE = 32
KNOWN_ATLAS = (256, 512, 1024, 2048, 1200, 1280, 1000, 800, 860, 4096, 640)


def fonts_in(data):
    """Yield (offset, dict) for every font header found in decompressed data."""
    out = []
    n = len(data)
    off = 0
    while off + HEADER + STRIDE <= n:
        if (struct.unpack_from('<I', data, off)[0] == 1
                and struct.unpack_from('<I', data, off + 4)[0] == 0
                and struct.unpack_from('<I', data, off + 8)[0] == 0):
            size, = struct.unpack_from('<Q', data, off + 12)
            fsize, line, ascent, aw, ah = struct.unpack_from('<5f', data, off + 20)
            count, pad = struct.unpack_from('<II', data, off + 40)
            ok = (0.0 < fsize < 400.0 and 0.0 < line < 400.0
                  and 0.0 < ascent <= 400.0
                  and aw in KNOWN_ATLAS and ah in KNOWN_ATLAS
                  and 0 < count < 60000
                  and off + HEADER + count * STRIDE <= n
                  and abs(size - (count * STRIDE + 48)) <= 64)
            if ok:
                table = off + HEADER
                cps = [struct.unpack_from('<I', data, table + i * STRIDE)[0]
                       for i in range(min(count, 8))]
                asc = all(cps[i] < cps[i + 1] for i in range(len(cps) - 1))
                if asc and cps[0] <= 0x20:
                    out.append((off, dict(size=size, font_size=fsize, line=line,
                                          ascent=ascent, atlas=(int(aw), int(ah)),
                                          count=count,
                                          cp_first=cps[0],
                                          cp_last=struct.unpack_from(
                                              '<I', data, table + (count - 1) * STRIDE)[0],
                                          size_field_ok=(pad in (0, 1)))))
                    off += HEADER + count * STRIDE
                    continue
        off += 4
    return out


def main(argv):
    with_patches = '--patches' in argv
    results = []
    for h in FONT_BUNDLES:
        names = [h]
        if with_patches:
            d = BUNDLE_DIR
            names += sorted(n for n in os.listdir(d)
                            if n.startswith(h + '.patch_') and not n.endswith('.stream'))
        for name in names:
            path = os.path.join(BUNDLE_DIR, name)
            if not os.path.exists(path):
                continue
            try:
                data, _ = read_bundle(path)
            except Exception as ex:
                print('%-26s SKIP (%s)' % (name, ex))
                continue
            found = fonts_in(data)
            if not found:
                continue
            print('%-26s %8d KB decompressed, %d font resource(s)'
                  % (name, len(data) // 1024, len(found)))
            for off, f in found:
                print('    @0x%-7X size=%-7d font=%-6.1f line=%-6.1f ascent=%-6.1f '
                      'atlas=%dx%d glyphs=%-5d cp=%d..%d'
                      % (off, f['size'], f['font_size'], f['line'], f['ascent'],
                         f['atlas'][0], f['atlas'][1], f['count'],
                         f['cp_first'], f['cp_last']))
                results.append((name, off, f))
    print('\n%d font resources total' % len(results))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
