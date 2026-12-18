"""Look for a baked glyph table inside the game executable.

Everything else has been ruled out: the bundle font resources are unused, the
streams contain none, and there is no TrueType file anywhere.  Yet the engine
uploads a 512x512 RGBA8 atlas whose contents we can rewrite, so its glyph
metrics must live somewhere -- most likely compiled into the executable as
static data.

A glyph record is 32 bytes: u32 codepoint followed by seven f32
(u, v, w, h, offx, offy, advance).  This scans the exe for a long run of such
records with ascending, small codepoints and coordinates inside a plausible
atlas.
"""
import struct
import sys

EXE = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\binaries\vermintide.exe"


def plausible(data, off, atlas_max=2048):
    """Is there a glyph record at off, and does a run start here?"""
    cp = struct.unpack_from('<I', data, off)[0]
    if cp > 0x2000:
        return 0
    u, v, w, h, ox, oy, adv = struct.unpack_from('<7f', data, off + 4)
    if not (0 <= u <= atlas_max and 0 <= v <= atlas_max):
        return 0
    if not (0 <= w <= 256 and 0 <= h <= 256):
        return 0
    if not (-64 <= ox <= 64 and -64 <= oy <= 128):
        return 0
    if not (0 <= adv <= 256):
        return 0
    # count the ascending run
    n = 1
    prev = cp
    cur = off + 32
    while cur + 32 <= len(data):
        ncp = struct.unpack_from('<I', data, cur)[0]
        if ncp != prev + 1:
            break
        nu, nv, nw, nh, nox, noy, nadv = struct.unpack_from('<7f', data, cur + 4)
        if not (0 <= nu <= atlas_max and 0 <= nv <= atlas_max):
            break
        if not (0 <= nw <= 256 and 0 <= nh <= 256):
            break
        prev = ncp
        n += 1
        cur += 32
        if n > 20000:
            break
    return n


def main():
    data = open(EXE, 'rb').read()
    print('exe %d bytes' % len(data))
    hits = []
    for off in range(0, len(data) - 64, 4):
        n = plausible(data, off)
        if n >= 40:
            hits.append((off, n))
    print('candidate tables (>=40 consecutive ascending records): %d' % len(hits))
    for off, n in hits[:20]:
        cp0 = struct.unpack_from('<I', data, off)[0]
        u, v, w, h = struct.unpack_from('<4f', data, off + 4)
        print('  @0x%-8X records=%-5d first cp=%d  u=%.1f v=%.1f w=%.1f h=%.1f'
              % (off, n, cp0, u, v, w, h))
    return 0


if __name__ == '__main__':
    sys.exit(main())
