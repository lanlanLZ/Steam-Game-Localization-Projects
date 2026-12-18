"""Minimal SWF (FWS) writer able to emit DefineFont2 fonts with quadratic
outlines taken straight from a TrueType file.

The game's Scaleform font library movies are cooked GFX files; the engine also
accepts a plain FWS movie (verified by replacing the whole RawData with a
header-only SWF and booting to the menu), so we can supply our own movie that
defines a font carrying CJK glyphs.
"""
import struct
import sys

sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.basePen import BasePen


class BitWriter(object):
    def __init__(self):
        self.buf = bytearray()
        self.acc = 0
        self.n = 0

    def bits(self, value, count):
        for i in range(count - 1, -1, -1):
            self.acc = (self.acc << 1) | ((value >> i) & 1)
            self.n += 1
            if self.n == 8:
                self.buf.append(self.acc)
                self.acc = 0
                self.n = 0

    def align(self):
        if self.n:
            self.acc <<= 8 - self.n
            self.buf.append(self.acc)
            self.acc = 0
            self.n = 0

    def signed(self, v, count):
        if v < 0:
            v += 1 << count
        self.bits(v & ((1 << count) - 1), count)

    def nbits(self, v):
        if v == 0:
            return 1
        return max(1, abs(v).bit_length() + 1)

    def data(self):
        self.align()
        return bytes(self.buf)


class OutlinePen(BasePen):
    """Collects TrueType outlines as (contours, advance) in font units."""

    def __init__(self, glyphSet):
        BasePen.__init__(self, glyphSet)
        self.contours = []
        self.cur = []
        self.start = None

    def _moveTo(self, p):
        if self.cur:
            self.contours.append(self.cur)
        self.cur = [('m', p)]
        self.start = p

    def _lineTo(self, p):
        self.cur.append(('l', p))

    def _curveToOne(self, p1, p2, p3):
        self.cur.append(('q', p1, p2, p3))

    def _qCurveToOne(self, p1, p2):
        self.cur.append(('q', p1, p2))

    def _closePath(self):
        if self.cur:
            self.contours.append(self.cur)
            self.cur = []

    def _endPath(self):
        self._closePath()

    def finish(self):
        if self.cur:
            self.contours.append(self.cur)
            self.cur = []
        return [c for c in self.contours if len(c) > 1]


def shape_records(contours, scale):
    """Encode one glyph outline as SWF shape records (fill style 1 = black)."""
    bw = BitWriter()
    # A font glyph shape starts directly with the bit counts: no style arrays
    # (those belong to DefineShape).  One fill bit -> style index 1 = solid.
    bw.bits(1, 4)          # NumFillBits
    bw.bits(0, 4)          # NumLineBits

    def move_to(dx, dy):
        nb = max(bw.nbits(dx), bw.nbits(dy))
        bw.bits(0, 1)      # non-edge
        bw.bits(0, 1)      # stateNewStyles
        bw.bits(0, 1)      # stateLineStyle
        bw.bits(0, 1)      # stateFillStyle1
        bw.bits(1, 1)      # stateFillStyle0
        bw.bits(1, 1)      # stateMoveTo
        bw.bits(nb, 5)
        bw.signed(dx, nb)
        bw.signed(dy, nb)
        bw.bits(1, 1)      # FillStyle0 index (1 bit, value 1)

    def line_to(dx, dy):
        nb = max(bw.nbits(dx), bw.nbits(dy))
        bw.bits(1, 1)      # edge
        bw.bits(1, 1)      # straight
        bw.bits(nb, 4)
        bw.bits(1, 1)      # general line
        bw.signed(dx, nb)
        bw.signed(dy, nb)

    def curve_to(cx, cy, ax, ay):
        nb = max(bw.nbits(cx), bw.nbits(cy), bw.nbits(ax), bw.nbits(ay))
        bw.bits(1, 1)      # edge
        bw.bits(0, 1)      # curved
        bw.bits(nb, 4)
        bw.signed(cx, nb); bw.signed(cy, nb)
        bw.signed(ax, nb); bw.signed(ay, nb)

    def t(p):
        return (int(round(p[0] * scale)), int(round(p[1] * scale)))

    for contour in contours:
        cur = (0, 0)
        started = False
        for seg in contour:
            if seg[0] == 'm':
                p = t(seg[1])
                move_to(p[0] - cur[0], p[1] - cur[1])
                cur = p
                started = True
            elif seg[0] == 'l':
                p = t(seg[1])
                line_to(p[0] - cur[0], p[1] - cur[1])
                cur = p
            elif seg[0] == 'q':
                if len(seg) == 3:
                    c, e = t(seg[1]), t(seg[2])
                else:
                    c, e = t(seg[1]), t(seg[3])
                curve_to(c[0] - cur[0], c[1] - cur[1], e[0] - c[0], e[1] - c[1])
                cur = e
        if not started:
            continue
    bw.align()
    bw.buf.extend(b'\x00\x00')
    return bw.data()


def rect(bw, xmin, xmax, ymin, ymax):
    nb = max(bw.nbits(xmin), bw.nbits(xmax), bw.nbits(ymin), bw.nbits(ymax))
    bw.bits(nb, 5)
    bw.signed(xmin, nb); bw.signed(xmax, nb)
    bw.signed(ymin, nb); bw.signed(ymax, nb)


def define_font2(font_path, chars, font_name, font_id=1, face=0, em=1024):
    font = TTFont(font_path, fontNumber=face)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upem = font['head'].unitsPerEm
    scale = em / float(upem)

    glyphs = []
    codes = []
    for ch in chars:
        cp = ord(ch)
        gname = cmap.get(cp)
        if gname is None:
            continue
        pen = OutlinePen(gs)
        gs[gname].draw(pen)
        contours = pen.finish()
        glyphs.append((cp, contours, font['hmtx'][gname][0]))
        codes.append(cp)
    if not glyphs:
        raise SystemExit('no glyphs')

    # --- shapes first: need offsets relative to offset table start
    shapes = []
    for cp, contours, adv in glyphs:
        shapes.append(shape_records(contours, scale))

    flags = 0x01 | 0x04 | 0x08 | 0x10 | 0x20   # hasLayout|smallText|ANSI|wideOffsets|wideCodes
    body = bytearray()
    body += struct.pack('<H', font_id)
    body += bytes([flags])
    body += bytes([0])                      # langCode
    name_bytes = font_name.encode('utf-8') + b'\x00'
    body += bytes([len(name_bytes)]) + name_bytes
    body += struct.pack('<H', len(glyphs))
    n = len(glyphs)
    # DefineFont3 keeps n+1 u32 offsets that start right after the count and
    # are measured from the start of the offset table; the first one therefore
    # equals the size of the table itself.
    offset_table_pos = len(body)
    body += b'\x00' * (4 * (n + 1))
    offsets = []
    for s in shapes:
        offsets.append(len(body) - offset_table_pos)
        body += s
    offsets.append(len(body) - offset_table_pos)
    for i, off in enumerate(offsets):
        struct.pack_into('<I', body, offset_table_pos + 4 * i, off)
    # layout table
    for cp, contours, adv in glyphs:
        body += struct.pack('<h', int(round(adv * scale)))
    for cp, contours, adv in glyphs:
        xs = [p[i] for c in contours for seg in c for p in seg[1:] if len(seg) > 1 for i in (0, 1)]
        # crude bounds
        pts = []
        for c in contours:
            for seg in c:
                for p in seg[1:]:
                    pts.append(p)
        if pts:
            xmin = int(round(min(p[0] for p in pts) * scale))
            xmax = int(round(max(p[0] for p in pts) * scale))
            ymin = int(round(min(p[1] for p in pts) * scale))
            ymax = int(round(max(p[1] for p in pts) * scale))
        else:
            xmin = xmax = ymin = ymax = 0
        bw = BitWriter()
        rect(bw, xmin, xmax, ymin, ymax)
        body += bw.data()
    body += struct.pack('<H', 0)            # kern count

    tag = bytearray()
    tag += struct.pack('<H', 0)             # placeholder for tag header
    payload = bytes(body)
    if len(payload) < 0x3f:
        header = struct.pack('<H', (75 << 6) | len(payload))
    else:
        header = struct.pack('<HI', (75 << 6) | 0x3f, len(payload))
    return header + payload


def build_movie(font_tags):
    body = bytearray()
    body += bytes([0x00])                    # RECT: nbits=0 -> empty stage
    body += struct.pack('<HH', 0x000C, 1)    # frame rate, frame count
    for t in font_tags:
        body += t
    body += struct.pack('<H', 0)             # End
    total = 8 + len(body)
    return b'FWS' + bytes([10]) + struct.pack('<I', total) + bytes(body)


def define_font_identity(font_path, chars, font_name, font_id=1, face=0,
                         max_code=127, em=1024):
    """DefineFont2 whose glyph index equals the character code (no code table).

    The cooked GFX fonts in this game store no code table at all: glyph slot i
    is character i.  Registering a font by name works with a normal code table,
    but glyph lookups only succeed when index == code.
    """
    from fontTools.ttLib import TTFont as _TTF
    font = _TTF(font_path, fontNumber=face)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upem = font['head'].unitsPerEm
    scale = em / float(upem)

    wanted = {}
    for ch in chars:
        cp = ord(ch)
        if cp <= max_code and cp in cmap:
            wanted[cp] = cmap[cp]

    n = max_code + 1
    shapes = []
    advances = []
    bounds = []
    for cp in range(n):
        gname = wanted.get(cp)
        if gname is None:
            shapes.append(b'')
            advances.append(0)
            bounds.append((0, 0, 0, 0))
            continue
        pen = OutlinePen(gs)
        gs[gname].draw(pen)
        contours = pen.finish()
        shapes.append(shape_records(contours, scale))
        advances.append(int(round(font['hmtx'][gname][0] * scale)))
        pts = [p for c in contours for seg in c for p in seg[1:] if len(seg) > 1]
        if pts:
            bounds.append((int(round(min(p[0] for p in pts) * scale)),
                           int(round(max(p[0] for p in pts) * scale)),
                           int(round(min(p[1] for p in pts) * scale)),
                           int(round(max(p[1] for p in pts) * scale))))
        else:
            bounds.append((0, 0, 0, 0))

    flags = 0x01 | 0x04 | 0x08 | 0x10 | 0x20
    body = bytearray()
    body += struct.pack('<H', font_id)
    body += bytes([flags, 0])
    name_bytes = font_name.encode('utf-8') + b'\x00'
    body += bytes([len(name_bytes)]) + name_bytes
    body += struct.pack('<H', n)
    table_pos = len(body)
    body += b'\x00' * (4 * n)
    offsets = []
    for s in shapes:
        offsets.append(len(body) - table_pos)
        body += s
    for i, off in enumerate(offsets):
        struct.pack_into('<I', body, table_pos + 4 * i, off)
    for adv in advances:
        body += struct.pack('<h', adv)
    for (xmin, xmax, ymin, ymax) in bounds:
        bw = BitWriter()
        rect(bw, xmin, xmax, ymin, ymax)
        body += bw.data()
    body += struct.pack('<H', 0)
    payload = bytes(body)
    if len(payload) < 0x3f:
        header = struct.pack('<H', (75 << 6) | len(payload))
    else:
        header = struct.pack('<HI', (75 << 6) | 0x3f, len(payload))
    return header + payload
