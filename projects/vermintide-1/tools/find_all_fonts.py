"""Find every bundle that contains a 'font' resource.

The resource type hash for "font" is murmur64a("font") = 9efe0a916aae7880.
Bundles are zlib chunked, so each file has to be decompressed before searching.

Prints one line per bundle that contains the type hash, with the count and the
first offsets, so we can see whether the four bundles we know about are really
the only ones.
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
TYPE_FONT = struct.pack('<Q', 0x9EFE0A916AAE7880)
TYPE_FONT_BE = struct.pack('>Q', 0x9EFE0A916AAE7880)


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
    files = [n for n in os.listdir(G)
             if not n.endswith('.stream') and os.path.isfile(os.path.join(G, n))]
    files.sort()
    print('scanning %d files' % len(files), flush=True)
    hits = 0
    for i, n in enumerate(files):
        data = read_tolerant(os.path.join(G, n))
        if not data:
            continue
        c1 = data.count(TYPE_FONT)
        c2 = data.count(TYPE_FONT_BE)
        if c1 or c2:
            offs = []
            j = 0
            while len(offs) < 6:
                k = data.find(TYPE_FONT, j)
                if k < 0:
                    break
                offs.append(hex(k))
                j = k + 1
            hits += 1
            print('%-34s %10d bytes  LE=%d BE=%d  %s'
                  % (n, len(data), c1, c2, offs), flush=True)
        if i % 100 == 0:
            print('... %d/%d' % (i, len(files)), flush=True)
    print('done, %d bundles contain the font type hash' % hits, flush=True)


if __name__ == '__main__':
    main()
