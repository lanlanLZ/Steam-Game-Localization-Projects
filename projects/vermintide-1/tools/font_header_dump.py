"""Dump the head of the boot font resource so the real layout can be read off.

The previous session assumed "glyph table starts at 0x400, 32-byte records of
u32 codepoint + 7 floats".  Decoding it that way yields codepoints 0 and
1097859072 (= 14.875f), so that layout is wrong.  This prints every 4-byte word
at a few alignments with both integer and float readings.
"""
import struct, zlib, os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"


def unpack(path):
    d = open(path, 'rb').read()
    magic, total, unk, first = struct.unpack_from('<4I', d, 0)
    out = bytearray(); pos = 16; size = first
    while True:
        if pos + size > len(d):
            break
        o = zlib.decompressobj()
        try:
            out += o.decompress(d[pos:pos + size]) + o.flush()
        except Exception:
            break
        pos += size
        if pos + 4 > len(d):
            break
        size = struct.unpack_from('<I', d, pos)[0]
        pos += 4
        if size == 0 or size > len(d):
            break
    return bytes(out[:total])


d = unpack(os.path.join(G, '33c9b8d393acaf70'))
print('unpacked %d bytes (magic=%s)' % (len(d), d[:4].hex(' ')))

start = int(sys.argv[1], 0) if len(sys.argv) > 1 else 0x00
count = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x100
print('offset      u32          float        |  u32          float')
for off in range(start, start + count, 8):
    a = struct.unpack_from('<I', d, off)[0]
    b = struct.unpack_from('<f', d, off)[0]
    c = struct.unpack_from('<I', d, off + 4)[0]
    e = struct.unpack_from('<f', d, off + 4)[0]
    print('%06X  %10d  %12.4f    | %10d  %12.4f' % (off, a, b, c, e))
