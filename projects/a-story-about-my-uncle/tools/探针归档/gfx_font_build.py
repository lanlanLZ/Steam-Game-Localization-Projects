"""Build a complete DefineFont3 tag (CJK ready) for the cooked GFX font movies.

The tag body layout is the one verified on the retail movie:

    fontID u16 | flags u8 | lang u8 | nameLen u8 | name+NUL
    numGlyphs u16 | offsets u32[n] | codeTableOffset u32 | codes u16[n]
    shapes | layout(ascent,descent,leading, advance[n], bounds[n], kerning)

Glyph shapes are written the way the retail font does it: 4 bits fill styles
count, 4 bits line styles count, then shape records, then EndShape.  A glyph is
one closed polygon filled with style 1.
"""
import struct
import sys

sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen

TAG_FONT3 = 75
EM = 20480          # DefineFont3 uses 1/20 pixel em
NIB = 5             # coordinate bit width inside bit-packed values


class Bits:
    def __init__(self):
        self.buf = bytearray()
        self.cur = 0
        self.n = 0

    def bit(self, v):
        if v:
            self.cur |= 1 << (7 - self.n)
        self.n += 1
        if self.n == 8:
            self.buf.append(self.cur)
            self.cur = 0
            self.n = 0

    def bits(self, v, count):
        for i in range(count - 1, -1, -1):
            self.bit((v >> i) & 1)

    def sbits(self, v, count):
        if v < 0:
            v += 1 << count
        self.bits(v & ((1 << count) - 1), count)

    def done(self):
        if self.n:
            self.buf.append(self.cur)
            self.cur = 0
            self.n = 0
        return bytes(self.buf)


def _rect(b, xmin, xmax, ymin, ymax, nib=NIB):
    """SWF RECT: 5 bit nbits, then signed fields."""
    b.bits(nib, 5)
    b.sbits(xmin, nib)
    b.sbits(xmax, nib)
    b.sbits(ymin, nib)
    b.sbits(ymax, nib)


def rect_bytes(xmin, xmax, ymin, ymax):
    b = Bits()
    _rect(b, xmin, xmax, ymin, ymax)
    return b.done()


class OutlinePen(BasePen):
    def __init__(self, glyphset):
        super().__init__(glyphset)
        self.contours = []
        self.cur = []

    def _moveTo(self, p):
        self._flush()
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        self.cur.append((p1, p2, p3))

    def _qCurveToOne(self, p1, p2):
        self.cur.append(('q', p1, p2))

    def _closePath(self):
        self._flush()

    def _endPath(self):
        self._flush()

    def _flush(self):
        if len(self.cur) > 2:
            self.contours.append(self.cur)
        self.cur = []


def glyph_shape(contours, scale):
    """Serialize contours as one filled polygon set (fill style 1)."""
    if not contours:
        return b'\x10\x00'          # fillbits=1 linebits=0 + EndShape
    b = Bits()
    b.bits(1, 4)                    # fill style count
    b.bits(0, 4)                    # line style count
    first = True
    for c in contours:
        pts = [p for p in c]
        start = pts[0]
        if first:
            # StyleChange: stateMoveTo + fill0/line0
            b.bit(0)
            b.bits(1, 5)            # moveTo flag
            b.bits(NIB - 2, 5)      # nbits for move delta
            b.sbits(int(start[0] * scale), NIB - 2)
            b.sbits(int(start[1] * scale), NIB - 2)
            first = False
        else:
            b.bit(0)
            b.bits(1, 5)
            b.bits(NIB - 2, 5)
            b.sbits(int(start[0] * scale), NIB - 2)
            b.sbits(int(start[1] * scale), NIB - 2)
        prev = start
        for p in pts[1:]:
            if isinstance(p, tuple) and p and p[0] == 'q':
                c1, end = p[1], p[2]
                dx = int(c1[0] * scale) - int(prev[0] * scale)
                dy = int(c1[1] * scale) - int(prev[1] * scale)
                dx2 = int(end[0] * scale) - int(c1[0] * scale)
                dy2 = int(end[1] * scale) - int(c1[1] * scale)
                b.bit(1)
                b.bit(0)
                b.bits(NIB, 4)
                b.bits(NIB, 4)
                b.sbits(dx, NIB)
                b.sbits(dy, NIB)
                b.sbits(dx2, NIB)
                b.sbits(dy2, NIB)
                prev = end
                continue
            if isinstance(p, tuple) and len(p) == 3:
                (c1, c2), end = (p[0], p[1]), p[2]
                dx1 = int(c1[0] * scale) - int(prev[0] * scale)
                dy1 = int(c1[1] * scale) - int(prev[1] * scale)
                dx2 = int(c2[0] * scale) - int(c1[0] * scale)
                dy2 = int(c2[1] * scale) - int(c1[1] * scale)
                b.bit(1)            # edge
                b.bit(1)            # curved
                b.bits(NIB, 4)
                b.bits(NIB, 4)
                b.sbits(dx1, NIB)
                b.sbits(dy1, NIB)
                b.sbits(dx2, NIB)
                b.sbits(dy2, NIB)
            else:
                dx = int(p[0] * scale) - int(prev[0] * scale)
                dy = int(p[1] * scale) - int(prev[1] * scale)
                if dx or dy:
                    b.bit(1)
                    b.bit(1)        # generalLine
                    b.bits(NIB, 4)
                    b.bits(NIB, 4)
                    b.sbits(dx, NIB)
                    b.sbits(dy, NIB)
            prev = p
    b.bit(0)                        # EndShape without new styles
    return b.done()


def glyph_bounds(contours):
    xs, ys = [], []
    for c in contours:
        for p in c:
            if isinstance(p, tuple) and p and p[0] == 'q':
                pts = [p[1], p[2]]
            elif isinstance(p, tuple) and len(p) == 3:
                pts = list(p)
            else:
                pts = [p]
            for q in pts:
                xs.append(q[0]); ys.append(q[1])
    if not xs:
        return 0, 0, 0, 0
    return int(min(xs)), int(max(xs)), int(min(ys)), int(max(ys))


class FontSource:
    def __init__(self, path, face=0):
        try:
            tc = TTCollection(path)
            self.font = tc.fonts[face]
        except Exception:
            self.font = TTFont(path, fontNumber=face)
        self.glyphset = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upem = self.font['head'].unitsPerEm
        self.ascent = self.font['hhea'].ascent * EM // self.upem
        self.descent = self.font['hhea'].descent * EM // self.upem

    def glyph(self, ch):
        gname = self.cmap.get(ord(ch))
        if not gname:
            return None
        pen = OutlinePen(self.glyphset)
        self.glyphset[gname].draw(pen)
        pen._flush()
        scale = EM / self.upem
        adv = self.glyphset[gname].width * scale
        return pen.contours, adv


def build_tag(name, font_path, chars, face=0, font_id=3, flags=0x8c, lang=1):
    src = FontSource(font_path, face)
    codes, shapes, advs, bounds = [], [], [], []
    # glyph 0: the .notdef, empty
    codes.append(0)
    shapes.append(b'\x10\x00')
    advs.append(int(EM))
    bounds.append((0, int(EM), 0, 0))
    for ch in chars:
        r = src.glyph(ch)
        if r is None:
            continue
        contours, adv = r
        shapes.append(glyph_shape(contours, EM / src.upem))
        codes.append(ord(ch))
        advs.append(int(adv))
        bounds.append(glyph_bounds(contours))

    n = len(shapes)
    nb = bytes([len(name)]) + name.encode('ascii') + b'\x00'
    head = struct.pack('<H', font_id) + bytes([flags, lang]) + nb
    head += struct.pack('<H', n)

    table_len = 4 * n + 4 + 2 * n
    pos = table_len
    offs = []
    for s in shapes:
        offs.append(pos)
        pos += len(s)
    body = bytearray(head)
    body += b''.join(struct.pack('<I', o) for o in offs)
    body += struct.pack('<I', table_len)
    body += b''.join(struct.pack('<H', c) for c in codes)
    body += b''.join(shapes)
    body += struct.pack('<hhh', int(src.ascent), int(src.descent), 0)
    body += b''.join(struct.pack('<h', int(a)) for a in advs)
    for (x0, x1, y0, y1) in bounds:
        sx = EM / src.upem
        body += rect_bytes(int(x0 * sx), int(x1 * sx), int(y0 * sx), int(y1 * sx))
    body += struct.pack('<H', 0)     # kerning count

    ln = len(body)
    hdr = struct.pack('<H', (TAG_FONT3 << 6) | 0x3f) + struct.pack('<I', ln)
    return hdr + bytes(body)


def splice_movie(movie, tag_off, old_total, new_tag):
    out = bytearray(movie[:tag_off])
    out += new_tag
    out += movie[tag_off + old_total:]
    struct.pack_into('<I', out, 4, len(out))
    return bytes(out)
