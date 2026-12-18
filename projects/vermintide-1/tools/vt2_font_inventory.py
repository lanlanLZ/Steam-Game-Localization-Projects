"""Unpack VT2's dedicated fonts package and inventory its font resources.

VT2 ships official Chinese, so this package is the reference implementation of
"how this engine family handles a CJK font".  Comparing it with VT1 tells us
what the engine expects a usable font resource to look like.
"""
import os
import struct
import sys

sys.path.insert(0, r"__WORKSPACE__\pylib")
sys.path.insert(0, r"__WORKSPACE__\vermintide2_cn\tools")

import zstandard as zstd

GAME = r"__STEAM_DIR__\steamapps\common\Warhammer Vermintide 2"
BUNDLE = os.path.join(GAME, "bundle")
DICT = os.path.join(BUNDLE, "compression.dictionary")
CHUNK = 64 * 1024
TYPE_FONT = struct.pack('<Q', 0x9EFE0A916AAE7880)


def load_dict():
    if os.path.exists(DICT):
        return zstd.ZstdCompressionDict(open(DICT, 'rb').read())
    return None


def read_bundle(path, dict_data):
    raw = open(path, 'rb').read()
    magic, total, zero = struct.unpack_from('<III', raw, 0)
    pos = 12
    out = bytearray()
    while len(out) < total:
        if pos + 4 > len(raw):
            break
        (csize,) = struct.unpack_from('<I', raw, pos)
        pos += 4
        frame = raw[pos:pos + csize]
        pos += csize
        if csize == 0:
            break
        dec = None
        for dctx in ([zstd.ZstdDecompressor(dict_data=dict_data), zstd.ZstdDecompressor()]
                     if dict_data else [zstd.ZstdDecompressor()]):
            try:
                dec = dctx.decompress(frame, max_output_size=CHUNK)
                break
            except Exception:
                continue
        if dec is None:
            break
        out += dec
    return bytes(out[:total]), magic


def fonts_in(data):
    """Collect both v1 and v2 font resources."""
    out = []
    i = 0
    while True:
        j = data.find(TYPE_FONT, i)
        if j < 0:
            break
        i = j + 1
        if j + 80 > len(data):
            continue
        ver = struct.unpack_from('<I', data, j + 16)[0]
        if ver not in (1, 2):
            continue
        # v1: fs at +20, count at +40, table at +44/+48
        # v2: fs at +48, count at +68, table at +76
        candidates = []
        if ver == 1:
            fs, line, asc, aw, ah = struct.unpack_from('<5f', data, j + 20)
            cnt = struct.unpack_from('<I', data, j + 40)[0]
            for tab in (j + 44, j + 48):
                candidates.append((fs, aw, ah, cnt, tab))
        else:
            fs, line, asc, aw, ah = struct.unpack_from('<5f', data, j + 48)
            cnt = struct.unpack_from('<I', data, j + 68)[0]
            candidates.append((fs, aw, ah, cnt, j + 76))
        for fs, aw, ah, cnt, tab in candidates:
            if not (4 <= fs <= 200 and 16 <= aw <= 8192 and 16 <= ah <= 8192):
                continue
            if not (0 < cnt < 200000) or tab + cnt * 32 > len(data):
                continue
            cps = [struct.unpack_from('<I', data, tab + k * 32)[0] for k in range(min(cnt, 4))]
            if any(c > 0x20000 for c in cps):
                continue
            out.append(dict(off=j, ver=ver, font_size=fs, atlas=(int(aw), int(ah)),
                            count=cnt, table=tab))
            break
    return out


def main():
    d = load_dict()
    print('dictionary:', 'yes' if d else 'no')
    for name in sys.argv[1:]:
        path = os.path.join(BUNDLE, name)
        data, magic = read_bundle(path, d)
        print('=== %s  magic=%#x  %d bytes' % (name, magic, len(data)))
        fonts = fonts_in(data)
        print('   font resources: %d' % len(fonts))
        for f in fonts:
            tab = f['table']
            cps = [struct.unpack_from('<I', data, tab + k * 32)[0] for k in range(f['count'])]
            han = sum(1 for c in cps if 0x4E00 <= c <= 0x9FFF)
            kana = sum(1 for c in cps if 0x3040 <= c <= 0x30FF)
            hangul = sum(1 for c in cps if 0xAC00 <= c <= 0xD7AF)
            print('   @0x%-8X v%d %5.0fpx atlas=%dx%d glyphs=%-6d han=%-5d kana=%-4d hangul=%d'
                  % (f['off'], f['ver'], f['font_size'], f['atlas'][0], f['atlas'][1],
                     f['count'], han, kana, hangul))


if __name__ == '__main__':
    main()
