"""True DefineFont3 layout for the cooked GFX movies + a builder that keeps the
original glyphs and appends new code/glyph pairs.

Body layout (verified on retail gfxfontlib.gfx, 'Florencesans SC'):

    fontID u16 | flags u8 | lang u8 | nameLen u8 | name+NUL
    numGlyphs u16
    offsets u32[n]                 (relative to the offset table start)
    codeTableOffset u32            (relative to the same start)
    codes u16[n]
    glyph shapes                   (offsets[i] points here)
    layout table                   (ascent/descent/leading, advance[n],
                                    bounds[n], kerning)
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
    n = struct.unpack_from('<H', d, body + 21)[0]
    tab = body + 23
    offs = [struct.unpack_from('<I', d, tab + 4 * i)[0] for i in range(n)]
    cto = struct.unpack_from('<I', d, tab + 4 * n)[0]
    codes = [struct.unpack_from('<H', d, tab + cto + 2 * i)[0] for i in range(n)]
    shapes = []
    for i in range(n):
        s = tab + offs[i]
        e = tab + (offs[i + 1] if i + 1 < n else cto)
        shapes.append(d[s:e])
    layout_start = tab + cto + 2 * n
    return {
        'code': code, 'off': off, 'body': body, 'end': end,
        'header': d[body:body + 21], 'n': n, 'tab': tab,
        'offs': offs, 'codes': codes, 'shapes': shapes,
        'layout': d[layout_start:end],
    }


def rebuild_font_tag(tag, extra):
    """extra: list of (code, shape_blob).  Existing glyphs are kept verbatim;
    the layout table is copied for the old glyphs and extended for the new."""
    codes = list(tag['codes'])
    shapes = list(tag['shapes'])
    for code, blob in extra:
        codes.append(code)
        shapes.append(blob)
    n = len(shapes)
    header = bytearray(tag['header'])

    extra_codes = [c for c, _ in extra]
    old_adv, old_bounds = parse_layout(tag['layout'], tag['n'])
    adv = list(old_adv)
    bounds = list(old_bounds)
    for code, blob in extra:
        adv.append(1024)                     # 1 em advance (font units)
        bounds.append(rect_bytes(0, 1024, 1024, 0))

    table_len = 4 * n + 4 + 2 * n
    body = bytearray(header)
    pos = table_len
    offsets = []
    for s in shapes:
        offsets.append(pos)
        pos += len(s)
    body += b''.join(struct.pack('<I', o) for o in offsets)
    body += struct.pack('<I', table_len)      # code table right after offsets
    body += b''.join(struct.pack('<H', c) for c in codes)
    body += b''.join(shapes)
    old = tag['layout']
    body += old[:6]                            # ascent/descent/leading
    body += b''.join(struct.pack('<h', a) for a in adv)
    body += b''.join(bounds)
    body += old[6 + 2 * tag['n'] + sum(len(b) for b in old_bounds):]  # kerning tail
    return encode_tag_header(TAG_FONT3, len(body)) + bytes(body)


def rect_bytes(xmin, xmax, ymax, ymin, nbits=15):
    """SWF RECT with fixed 15-bit fields (keeps parsing simple)."""
    bits = 5
    out = bytes([0xE0 | bits])  # nbits=15 => 1110 1111 -> 0xEF actually
    out = bytes([(0xF << 4) | 0x00])  # placeholder, replaced below
    raise NotImplementedError


def parse_layout(layout, n):
    """Best-effort: advance table starts at byte 6, bounds follow."""
    adv = [struct.unpack_from('<h', layout, 6 + 2 * i)[0] for i in range(n)]
    return adv, []
