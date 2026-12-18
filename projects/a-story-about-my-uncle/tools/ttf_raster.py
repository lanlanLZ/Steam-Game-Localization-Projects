# -*- coding: utf-8 -*-
"""Minimal TrueType rasterizer (no PIL): outlines -> anti-aliased alpha bitmap.

TrueType quadratic contours may run several off-curve points in a row; the
on-curve point between two off-curve points is implied at their midpoint.  This
module handles that the way FreeType does (without it CJK glyphs come out
mangled).
"""
import sys, math

sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.transformPen import TransformPen


class FlattenPen(object):
    def __init__(self, steps, glyph_set=None):
        self.steps = max(3, steps)
        self.glyph_set = glyph_set
        self.polys = []
        self.cur = []
        self.start = None
        self.last = None

    # segment pen API
    def moveTo(self, pt):
        if len(self.cur) > 2:
            self.polys.append(self.cur)
        self.cur = [pt]
        self.start = pt
        self.last = pt

    def lineTo(self, pt):
        self.cur.append(pt)
        self.last = pt

    def curveTo(self, *pts):
        p0 = self.last
        if len(pts) == 3:
            c1, c2, p3 = pts
            n = self.steps
            for i in range(1, n + 1):
                t = i / float(n)
                mt = 1 - t
                self.cur.append((mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p3[0],
                                 mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p3[1]))
            self.last = p3
        elif len(pts) == 2:
            c, p2 = pts
            n = self.steps
            for i in range(1, n + 1):
                t = i / float(n)
                mt = 1 - t
                self.cur.append((mt * mt * p0[0] + 2 * mt * t * c[0] + t * t * p2[0],
                                 mt * mt * p0[1] + 2 * mt * t * c[1] + t * t * p2[1]))
            self.last = p2

    def qCurveTo(self, *points):
        pts = list(points)
        if pts and pts[-1] is None:
            pts[-1] = self.start
        ctrls = pts[:-1]
        end = pts[-1]
        prev = self.last
        for k, c in enumerate(ctrls):
            if k + 1 < len(ctrls):
                nxt = ctrls[k + 1]
                target = ((c[0] + nxt[0]) / 2.0, (c[1] + nxt[1]) / 2.0)
            else:
                target = end
            n = self.steps
            for i in range(1, n + 1):
                t = i / float(n)
                mt = 1 - t
                self.cur.append((mt * mt * prev[0] + 2 * mt * t * c[0] + t * t * target[0],
                                 mt * mt * prev[1] + 2 * mt * t * c[1] + t * t * target[1]))
            prev = target
        self.last = end

    def closePath(self):
        if len(self.cur) > 2:
            self.polys.append(self.cur)
        self.cur = []

    def endPath(self):
        self.closePath()

    def addComponent(self, glyphName, transform):
        if self.glyph_set is not None:
            tp = TransformPen(self, transform)
            self.glyph_set[glyphName].draw(tp)

    def draw(self, glyph_set, glyph_name):
        self.polys = []
        glyph_set[glyph_name].draw(self)


class Rasterizer(object):
    def __init__(self, font_path, face_index=0):
        if font_path.lower().endswith('.ttc'):
            self.font = TTCollection(font_path).fonts[face_index]
        else:
            self.font = TTFont(font_path)
        self.upem = self.font['head'].unitsPerEm
        self.glyph_set = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.hmtx = self.font['hmtx']
        self.ascent = self.font['hhea'].ascent * 1.0 / self.upem
        self.descent = -self.font['hhea'].descent * 1.0 / self.upem

    def has(self, ch):
        return ord(ch) in self.cmap

    def advance(self, ch, px):
        gn = self.cmap.get(ord(ch))
        if gn is None:
            return None
        aw, _ = self.hmtx[gn]
        return aw * px / float(self.upem)

    def render(self, ch, px, ss=8):
        """Return dict(w,h,alpha,ink_top,ascent_px): tight alpha bitmap; the
        y coordinate of the ink top is measured from the top of a cell whose
        height is ascent_px + descent_px (baseline at ascent_px)."""
        gn = self.cmap.get(ord(ch))
        if gn is None:
            return None
        pen = FlattenPen(max(6, int(px * 1.5)), self.glyph_set)
        pen.draw(self.glyph_set, gn)
        if not pen.polys:
            return None
        scale = px / float(self.upem)
        asc_px = self.ascent * px
        desc_px = self.descent * px
        polys = [[(x * scale, asc_px - y * scale) for (x, y) in poly] for poly in pen.polys]
        xs = [p[0] for poly in polys for p in poly]
        ys = [p[1] for poly in polys for p in poly]
        x0 = int(math.floor(min(xs))) - 1
        x1 = int(math.ceil(max(xs))) + 1
        y0 = int(math.floor(min(ys))) - 1
        y1 = int(math.ceil(max(ys))) + 1
        w = max(1, x1 - x0)
        h = max(1, y1 - y0)

        edges = []
        for poly in polys:
            n = len(poly)
            for i in range(n):
                ax, ay = poly[i]
                bx, by = poly[(i + 1) % n]
                if abs(ay - by) < 1e-9:
                    continue
                # non-zero winding: keep the contour direction with the edge
                d = 1 if by > ay else -1
                edges.append((ay, by, ax, (bx - ax) / (by - ay), d))
        if not edges:
            return None

        abuf = bytearray()
        for row in range(h):
            cov = [0.0] * w
            hit = False
            for k in range(ss):
                yy = y0 + (row + (k + 0.5) / ss)
                xs_hit = []
                for (ay, by, ax, dxdy, d) in edges:
                    if (ay <= yy < by) or (by <= yy < ay):
                        xs_hit.append((ax + (yy - ay) * dxdy, d))
                if len(xs_hit) < 2:
                    continue
                hit = True
                xs_hit.sort()
                spans = []
                wind = 0
                start = None
                for (x, d) in xs_hit:
                    if wind == 0:
                        start = x
                    wind += d
                    if wind == 0 and start is not None:
                        spans.append((start, x))
                for (sx, ex) in spans:
                    if ex <= sx:
                        continue
                    sx -= x0
                    ex -= x0
                    if ex <= 0 or sx >= w:
                        continue
                    sx = max(sx, 0.0)
                    ex = min(ex, float(w))
                    i0, i1 = int(sx), int(ex)
                    if i0 == i1:
                        cov[i0] += (ex - sx)
                    else:
                        cov[i0] += (i0 + 1 - sx)
                        for i in range(i0 + 1, i1):
                            cov[i] += 1.0
                        if i1 < w:
                            cov[i1] += (ex - i1)
            if hit:
                abuf.extend(min(255, int(round(255.0 * c / ss))) for c in cov)
            else:
                abuf.extend(b'\x00' * w)
        alpha = bytes(abuf)
        top = 0
        while top < h and max(alpha[top * w:(top + 1) * w]) == 0:
            top += 1
        bot = h - 1
        while bot >= top and max(alpha[bot * w:(bot + 1) * w]) == 0:
            bot -= 1
        if top > bot:
            return None
        hh = bot - top + 1
        return dict(w=w, h=hh, alpha=alpha[top * w:(bot + 1) * w],
                    ink_top=y0 + top, ascent_px=asc_px, descent_px=desc_px)
