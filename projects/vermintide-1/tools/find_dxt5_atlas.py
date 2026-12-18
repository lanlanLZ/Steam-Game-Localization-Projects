"""Locate the DXT5 (BC3) atlas that the engine decodes into the font texture.

The uploaded atlas has one RGB colour (pure white) and alpha quantised to ~8
values per 4x4 block -- the signature of BC3 decoding.  So the source is a
compressed DDS, which is why comparing against uncompressed DDS payloads found
nothing.

This scans every bundle for 512x512 DXT5 DDS files, decodes just enough blocks
to cover the first two texel rows, and compares that against the dump.
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
DUMP = os.path.join(GAME, "binaries", "vcn_tex", "orig_1_512x512.bin")

# alpha codes, exactly as BC3 defines them
def build_alpha_table(a0, a1):
    t = [a0, a1]
    if a0 > a1:
        for i in range(1, 7):
            t.append(((7 - i) * a0 + i * a1) // 7)
    else:
        for i in range(1, 5):
            t.append(((5 - i) * a0 + i * a1) // 5)
        t += [0, 255]
    return t


def decode_rows(block_data, width, rows):
    """Decode the first `rows` texel rows of a BC3 texture."""
    bw = (width + 3) // 4
    need_blocks = bw * ((rows + 3) // 4)
    out = np.zeros((((rows + 3) // 4) * 4, width), dtype=np.uint8)
    for bi in range(min(need_blocks, len(block_data) // 16)):
        blk = block_data[bi * 16:(bi + 1) * 16]
        if len(blk) < 16:
            break
        a0, a1 = blk[0], blk[1]
        bits = int.from_bytes(blk[2:8], 'little')
        table = build_alpha_table(a0, a1)
        by, bx = divmod(bi, bw)
        for py in range(4):
            for px in range(4):
                code = (bits >> (3 * (py * 4 + px))) & 7
                out[by * 4 + py, bx * 4 + px] = table[code]
    return out


def candidates(data):
    i = 0
    while True:
        j = data.find(b'DDS ', i)
        if j < 0:
            return
        i = j + 4
        if j + 128 > len(data):
            continue
        h = struct.unpack_from('<I', data, j + 12)[0]
        w = struct.unpack_from('<I', data, j + 16)[0]
        fourcc = data[j + 84:j + 88]
        if w == 512 and h == 512 and fourcc == b'DXT5':
            yield j, j + 128


def main():
    target = open(DUMP, 'rb').read()
    want = np.frombuffer(target, dtype=np.uint8).reshape(512, 512, 4)[:, :, 3]
    want2 = want[:2, :].ravel()
    files = [n for n in sorted(os.listdir(BUNDLE)) if not n.endswith('.stream')]
    print('scanning %d bundles for 512x512 DXT5 ...' % len(files))
    hits = 0
    for n in files:
        p = os.path.join(BUNDLE, n)
        try:
            data, _ = read_bundle(p)
        except Exception:
            continue
        if not data:
            continue
        for off, pix in candidates(data):
            alpha = decode_rows(data[pix:pix + 128 * 16], 512, 2)
            got = alpha[:2, :].ravel()
            same = int((got == want2).sum())
            ratio = same / len(want2)
            if ratio > 0.9:
                hits += 1
                print('  MATCH %.1f%%  %s @0x%X' % (ratio * 100, n, off))
            elif ratio > 0.5:
                print('  close %.1f%%  %s @0x%X' % (ratio * 100, n, off))
    print('matches: %d' % hits)
    return 0


if __name__ == '__main__':
    sys.exit(main())
