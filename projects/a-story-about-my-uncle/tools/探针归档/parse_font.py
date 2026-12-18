"""Parse the DefineFont3 tag inside the game's cooked GFX font movie.

Goal: learn the exact on-disk layout so we can rebuild it with CJK glyphs.
Prints glyph count, offset table, code table (if any), and where the glyph
shape blobs and the layout table start/end.
"""
import struct
import sys


def find_tag(d, code):
    o = 8
    while o + 2 <= len(d):
        h = struct.unpack_from('<H', d, o)[0]
        c, ln = h >> 6, h & 0x3f
        p = o + 2
        if ln == 0x3f:
            ln = struct.unpack_from('<I', d, p)[0]
            p += 4
        if c == code:
            return o, p, ln
        if c == 0:
            break
        o = p + ln
    return None


def scan_font(d):
    """Find a DefineFont2/3 tag by validating its header (tag walkers choke on GFX)."""
    for code_byte in (0x12, 0x30):
        o = 0
        while True:
            o = d.find(bytes([0xff, code_byte]), o + 1)
            if o < 0:
                break
            h = struct.unpack_from('<H', d, o)[0]
            code = h >> 6
            if code not in (48, 75):
                continue
            p = o + 2
            ln = h & 0x3f
            if ln == 0x3f:
                ln = struct.unpack_from('<I', d, p)[0]
                p += 4
            if ln < 20 or p + ln > len(d):
                continue
            try:
                b = p
                flags = d[b + 2]
                o2 = b + 3 + 2
                nlen = d[o2 - 1]
                if not 4 <= nlen <= 64:
                    continue
                name = d[o2:o2 + nlen - 1]
                if not all(32 <= c < 127 for c in name):
                    continue
                o3 = o2 + nlen
                n = struct.unpack_from('<H', d, o3)[0]
                if not 1 <= n <= 5000:
                    continue
                off_base = o3 + 2
                offs = [struct.unpack_from('<I', d, off_base + 4 * i)[0] for i in range(n)]
                if not offs[0] >= 4 * n or offs != sorted(offs):
                    continue
                print('candidate @%d code=%d len=%d name=%r n=%d' % (o, code, ln, name, n))
                return o, p, ln
            except Exception:
                continue
    return None


def main(path):
    d = open(path, 'rb').read()
    res = scan_font(d)
    if not res:
        raise SystemExit('no font tag')
    tag_off, body, ln = res
    end = body + ln
    fid = struct.unpack_from('<H', d, body)[0]
    flags = d[body + 2]
    o = body + 3
    if flags & 0x01:                 # hasLayout
        pass
    lang = d[o]; o += 1
    nlen = d[o]; o += 1
    name = d[o:o + nlen - 1].decode('latin-1')
    o += nlen
    n = struct.unpack_from('<H', d, o)[0]; o += 2
    print('tag@%d body@%d len=%d fontID=%d flags=0x%02x lang=%d name=%r glyphs=%d'
          % (tag_off, body, ln, fid, flags, lang, name, n))
    off_base = o
    offs = [struct.unpack_from('<I', d, off_base + 4 * i)[0] for i in range(n)]
    o = off_base + 4 * n
    print('offset table @%d (relative base %d), first=%d last=%d, data spans %d..%d'
          % (off_base, off_base, offs[0], offs[-1], off_base + offs[0], off_base + offs[-1]))
    # where do shapes actually start?  expect off_base + offs[0]
    shape0 = off_base + offs[0]
    print('shape[0] at %d, bytes %s' % (shape0, d[shape0:shape0 + 12].hex(' ')))
    # glyph 65 out of curiosity
    if n > 66:
        s65 = off_base + offs[65]
        print('glyph 65 at %d len %d bytes %s' % (s65, offs[66] - offs[65], d[s65:s65 + 10].hex(' ')))
    # the layout table follows the last glyph; work out where it is
    last_end = off_base + offs[-1]
    print('after last offset value: %d, tag end %d' % (last_end, end))
    # dump the tail so we can locate advances / bounds
    tail = d[end - 64:end]
    print('tag tail', tail.hex(' '))
    return d, body, end, off_base, offs


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'work/fonts_en.gfx')
