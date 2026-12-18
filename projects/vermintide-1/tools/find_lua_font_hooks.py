"""Search every bundle for Lua/UI keywords related to fonts and localisation.

The VT2 project hooked Localize() from Lua, which suggests VT1's UI text and
font selection may also live in Lua.  If so, font choice could be overridden
from a VMF mod instead of chasing C++ data.

Scans decompressed bundles (skipping the huge texture packs) for a handful of
keywords and reports which bundles contain them.
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
KEYWORDS = [
    b'hell_shark',
    b'UIFontByResolution',
    b'font_type',
    b'Localize',
    b'localize',
    b'gw_body',
    b'font_settings',
    b'gui_font',
]
MAX_BUNDLE = 60 * 1024 * 1024      # scripts are small; skip texture packs


def read_tolerant(path):
    raw = open(path, 'rb').read()
    if len(raw) < 16:
        return None
    magic, total, unk, first = struct.unpack_from('<4I', raw, 0)
    if magic not in (0xF0000004, 0xF0000005):
        return None
    out = bytearray()
    pos, size = 16, first
    while True:
        if size <= 0 or pos + size > len(raw):
            break
        try:
            part = zlib.decompressobj().decompress(raw[pos:pos + size])
        except Exception:
            break
        out += part
        pos += size
        if len(out) >= total:
            break
        if pos + 4 > len(raw):
            break
        size = struct.unpack_from('<I', raw, pos)[0]
        pos += 4
    return bytes(out)


def main():
    files = [n for n in sorted(os.listdir(G))
             if not n.endswith('.stream') and os.path.isfile(os.path.join(G, n))]
    print('scanning %d files' % len(files), flush=True)
    for n in files:
        path = os.path.join(G, n)
        if os.path.getsize(path) > MAX_BUNDLE:
            continue
        data = read_tolerant(path)
        if not data:
            continue
        hits = {k: data.count(k) for k in KEYWORDS}
        hits = {k: v for k, v in hits.items() if v}
        if hits:
            pretty = ', '.join('%s=%d' % (k.decode(), v) for k, v in hits.items())
            print('%-34s %9d  %s' % (n, len(data), pretty), flush=True)
    print('done', flush=True)


if __name__ == '__main__':
    main()
