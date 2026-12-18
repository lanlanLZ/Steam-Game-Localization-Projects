"""Rebuild one font tag inside a cooked GFX movie (probe: replace one glyph).

Layout learned from the retail movie (gfxfontlib.gfx, tag @64499):

    tag header   : (code<<6)|len  [len=0x3f -> u32 length]
    body         : fontID u16, flags u8, lang u8, nameLen u8, name+NUL,
                   numGlyphs u16, offsets u32[numGlyphs] (relative to the
                   offset table start), glyph shape blobs, layout table.
"""
import struct

TAG_FONT3 = 75


def read_tag_header(d, o):
    h = struct.unpack_from('<H', d, o)[0]
    code, ln = h >> 6, h & 0x3f
    p = o + 2
    if ln == 0x3f:
        ln = struct.unpack_from('<I', d, p)[0]
        p += 4
    return code, ln, p


def encode_tag_header(code, ln):
    if ln < 0x3f:
        return struct.pack('<H', (code << 6) | ln)
    return struct.pack('<HI', (code << 6) | 0x3f, ln)


def split_font_tag(d, off):
    code, ln, body = read_tag_header(d, off)
    end = body + ln
    o = body + 3          # fontID(2) + flags(1)
    o += 1                # lang
    nlen = d[o]
    o += 1 + nlen
    n = struct.unpack_from('<H', d, o)[0]
    table = o + 2
    offs = [struct.unpack_from('<I', d, table + 4 * i)[0] for i in range(n)]
    shapes = []
    for i in range(n):
        s = table + offs[i]
        e = table + (offs[i + 1] if i + 1 < n else offs[-1] + (end - table - offs[-1]) - 0)
        shapes.append((s, e))
    # layout table = everything after the last glyph
    last = table + offs[-1]
    # last glyph ends where layout starts; find it as the max of shape starts
    layout_start = max(s for s, e in shapes[1:]) if n > 1 else last
    layout_start = table + offs[-1]
    return {
        'code': code,
        'off': off,
        'body': body,
        'end': end,
        'header': d[body:table],
        'n': n,
        'table': table,
        'offs': offs,
        'shapes': [d[table + offs[i]: table + (offs[i + 1] if i + 1 < n else offs[-1])] for i in range(n)],
        'layout': d[layout_start:end],
    }


def rebuild_font_tag(tag, shapes=None):
    shapes = shapes if shapes is not None else tag['shapes']
    n = len(shapes)
    header = bytearray(tag['header'])
    struct.pack_into('<H', header, len(header) - 2, n)
    table_len = 4 * n
    body = bytearray(header)
    offsets = []
    pos = table_len
    blobs = bytearray()
    for s in shapes:
        offsets.append(pos)
        blobs += s
        pos += len(s)
    body += b''.join(struct.pack('<I', o) for o in offsets)
    body += blobs
    body += tag['layout']
    return encode_tag_header(TAG_FONT3, len(body)) + bytes(body)


def splice_movie(movie, tag_off, old_total, new_tag):
    out = bytearray(movie[:tag_off])
    out += new_tag
    out += movie[tag_off + old_total:]
    struct.pack_into('<I', out, 4, len(out))
    return bytes(out)
