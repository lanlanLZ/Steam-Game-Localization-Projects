"""Find which bundle file (if any) holds the font atlas the engine uploads.

The probe dumped the atlas's original pixel data right before
CreateTexture2D.  Comparing that dump against every embedded DDS tells us
whether the atlas really comes from a bundle, and if so exactly which one --
which is what all the earlier "edited the atlas, nothing changed" attempts
needed to know.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
DUMP = os.path.join(GAME, "binaries", "vcn_tex", "orig_1_512x512.bin")


def dds_payloads(data):
    """Yield (offset, width, height, fmt, pixel_offset) for embedded DDS files."""
    i = 0
    while True:
        j = data.find(b'DDS ', i)
        if j < 0:
            return
        i = j + 4
        if j + 128 > len(data):
            continue
        h = struct.unpack_from('<I', data, j + 4)[0]
        w = struct.unpack_from('<I', data, j + 16)[0]
        pf_flags = struct.unpack_from('<I', data, j + 80)[0]
        fourcc = data[j + 84:j + 88]
        fmt = 'RGBA8' if not (pf_flags & 0x4) else fourcc.decode('latin1', 'replace')
        yield j, w, h, fmt, j + 128


def main():
    if not os.path.exists(DUMP):
        print('no dump at', DUMP)
        return 1
    target = open(DUMP, 'rb').read()
    probe = target[:4096]
    print('dump %d bytes, head=%s' % (len(target), target[:8].hex()))

    files = [n for n in sorted(os.listdir(BUNDLE)) if not n.endswith('.stream')]
    print('scanning %d bundles for a 512x512 DDS whose pixels match...' % len(files))
    matches = []
    for n in files:
        p = os.path.join(BUNDLE, n)
        try:
            data, _ = read_bundle(p)
        except Exception:
            continue
        if not data:
            continue
        for off, w, h, fmt, pix in dds_payloads(data):
            if w != 512 or h != 512:
                continue
            if fmt != 'RGBA8':
                continue
            seg = data[pix:pix + 4096]
            if seg == probe:
                matches.append((n, off))
                print('  EXACT MATCH: %s @0x%X' % (n, off))
            else:
                # report a rough similarity so we can see near misses
                same = sum(1 for a, b in zip(seg, probe) if a == b)
                ratio = same / max(1, len(seg))
                if ratio > 0.75:
                    print('  close (%.0f%%): %s @0x%X fmt=%s' % (ratio * 100, n, off, fmt))
    print('matches: %d' % len(matches))
    return 0


if __name__ == '__main__':
    sys.exit(main())
