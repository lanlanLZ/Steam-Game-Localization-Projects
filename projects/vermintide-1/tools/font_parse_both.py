"""Font resource parser that understands both bundle layouts we have seen.

Layout A (boot / menu / post_localization / f9818e):
    V+0   u32 version = 1
    V+4   u32 0
    V+8   u32 0
    V+12  u64 data_size
    V+20  5 x f32  font_size, line, ascent, atlas_w, atlas_h
    V+40  u32 glyph_count
    V+44  u32 padding
    V+48  glyph table

Layout B (9e13b2414b41b842):
    V+0   u32 version = 1
    V+4   u64 resource_size          (43046)
    V+12  u64 font_data_size         (7232 / 6204)
    V+20  5 x f32 same as above
    V+40  u32 glyph_count
    V+44  glyph table

The table start is ambiguous between the two, so it is resolved by checking
which candidate offset yields ascending, plausible codepoints.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TYPE_FONT = 0x9EFE0A916AAE7880
TYPE_FONT_BYTES = struct.pack('<Q', TYPE_FONT)


def parse_font_at(data, v):
    """v = offset of the version field. Returns dict or None."""
    if v + 44 + 32 * 8 > len(data):
        return None
    if struct.unpack_from('<I', data, v)[0] != 1:
        return None
    fs, line, asc, aw, ah = struct.unpack_from('<5f', data, v + 20)
    count = struct.unpack_from('<I', data, v + 40)[0]
    if not (4.0 <= fs <= 200.0 and 4.0 <= line <= 200.0 and 0.0 < asc <= 200.0):
        return None
    if not (16.0 <= aw <= 4096.0 and 16.0 <= ah <= 4096.0):
        return None
    if not (0 < count < 40000):
        return None
    for table in (v + 44, v + 48):
        if table + count * 32 > len(data):
            continue
        ok = True
        prev = -1
        first = struct.unpack_from('<I', data, table)[0]
        start_i = 1 if first == 0xFFFFFFFF else 0    # these fonts start with a sentinel
        if start_i == 0 and first > 0x40:
            continue
        for i in range(start_i, min(count, 8)):
            cp = struct.unpack_from('<I', data, table + i * 32)[0]
            if i == start_i:
                if cp > 0x40:
                    ok = False
                    break
            elif cp <= prev or cp > 0x3000:
                ok = False
                break
            prev = cp
            u, vv, w, h = struct.unpack_from('<4f', data, table + i * 32 + 4)
            if not (0 <= u <= aw and 0 <= vv <= ah and 0 <= w <= aw and 0 <= h <= ah):
                ok = False
                break
        if ok:
            return dict(ver_off=v, table=table, count=count, font_size=fs,
                        line=line, ascent=asc, atlas=(int(aw), int(ah)))
    return None


def fonts_in(data):
    out = []
    i = 0
    n = len(data)
    while True:
        j = data.find(TYPE_FONT_BYTES, i)
        if j < 0:
            break
        i = j + 1
        if j + 16 + 48 > n:
            continue
        info = parse_font_at(data, j + 16)
        if info:
            info['id_off'] = j
            out.append(info)
    return out


if __name__ == '__main__':
    from bundle_tool import read_bundle
    for path in sys.argv[1:]:
        data, _ = read_bundle(path)
        fonts = fonts_in(data)
        print('%-30s %10d bytes  %d font(s)' % (os.path.basename(path), len(data), len(fonts)))
        for f in fonts:
            print('    @0x%-8X table=0x%-8X %.0fpx atlas=%dx%d glyphs=%d'
                  % (f['id_off'], f['table'], f['font_size'],
                     f['atlas'][0], f['atlas'][1], f['count']))
