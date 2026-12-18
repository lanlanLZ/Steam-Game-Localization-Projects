"""Find the true font glyph-record layout in a Stingray bundle.

Method: a glyph table is a fixed-stride array.  The codepoint column must be
(a) a small integer, (b) strictly increasing across records.  So for each
candidate stride and each 4-byte field offset, count how many consecutive
records satisfy that, starting from a candidate table base.  Whatever scores
highest is the layout.

Usage:  python font_layout_find.py [bundle-hash] [search-start] [search-len]
"""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
PATH = os.path.join(G, sys.argv[1] if len(sys.argv) > 1 else '33c9b8d393acaf70')
data, _ = read_bundle(PATH)
print('bundle %s -> %d bytes decompressed' % (os.path.basename(PATH), len(data)))


def u32(off):
    return struct.unpack_from('<I', data, off)[0]


def f32(off):
    return struct.unpack_from('<f', data, off)[0]


def find_float(value, start=0, end=0x2000):
    pat = struct.pack('<f', value)
    out, i = [], start
    while True:
        j = data.find(pat, i, end)
        if j < 0:
            return out
        if j % 4 == 0:
            out.append(j)
        i = j + 1


print('aligned float hits in first 0x2000:')
for v in (32.0, 24.0, 256.0, 512.0, 193.0, 189.0):
    print('  %6.1f -> %s' % (v, [hex(x) for x in find_float(v)][:8]))

best = None
for stride in (32, 36, 40, 28):
    for field in range(0, stride, 4):
        for base in range(0x300, 0x900):
            n = 0
            prev = -1
            while True:
                off = base + n * stride
                if off + stride > len(data):
                    break
                cp = u32(off + field)
                if cp < 0x20 or cp > 0x3000 or cp <= prev:
                    break
                prev = cp
                n += 1
            if n >= 40 and (best is None or n > best[0]):
                best = (n, stride, field, base)
print('\nbest run: %d records, stride=%d, codepoint field=+%d, table base=%s'
      % (best[0], best[1], best[2], hex(best[3])))

n, stride, field, base = best
print('\nfirst 8 records (all u32 fields, then floats):')
for k in range(8):
    off = base + k * stride
    words = [u32(off + i) for i in range(0, stride, 4)]
    floats = ['%.2f' % f32(off + i) for i in range(0, stride, 4)]
    print('  [%d] u32=%s' % (k, words))
    print('       f32=%s' % floats)
print('\ncodepoints first 20:', [u32(base + k * stride + field) for k in range(20)])
print('last 5:', [u32(base + k * stride + field) for k in range(n - 5, n)])
