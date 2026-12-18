# -*- coding: utf-8 -*-
"""Text drawing helpers: render a string with GDI at a given pixel size,
threshold to 1-bit, and composite onto RGBA page buffers."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cjkrender


def render_line(text, px, face="SimSun", aa=True, threshold=128):
    """Render text at px height. Returns (w, h, alpha bitmap bytes, list of per-char advance x)."""
    r = cjkrender.GdiRenderer(face, px)
    try:
        glyphs = []
        x = 0
        for ch in text:
            g = r.render(ch)
            adv = px if ord(ch) > 0x2E7F else r.measure_advance(ch)
            if g is None:
                glyphs.append((ch, None, x, adv))
            else:
                gw, gh, alpha, minx, miny = g
                glyphs.append((ch, (gw, gh, alpha, minx, miny), x, adv))
            x += adv
        total = x
        # vertical extent
        tops = [g[1][4] + 0 for g in glyphs if g[1]]
        bots = [g[1][4] + g[1][1] for g in glyphs if g[1]]
        top = min(tops) if tops else 0
        bot = max(bots) if bots else px
        h = max(1, bot - top)
        canvas = bytearray(total * h)
        for ch, g, gx, adv in glyphs:
            if not g:
                continue
            gw, gh, alpha, minx, miny = g
            for yy in range(gh):
                dy = miny + yy - top
                if dy < 0 or dy >= h:
                    continue
                for xx in range(gw):
                    a = alpha[yy * gw + xx]
                    if not a:
                        continue
                    if aa:
                        val = a
                    else:
                        val = 255 if a >= threshold else 0
                    dx = gx + minx + xx
                    if 0 <= dx < total:
                        canvas[dy * total + dx] = max(canvas[dy * total + dx], val)
        return total, h, bytes(canvas), top
    finally:
        r.close()


def blit_alpha(page_w, page, x0, y0, w, h, alpha, color, aa=True, threshold=128):
    """Composite an alpha bitmap onto an RGBA bytearray at (x0,y0)."""
    r, g, b = color
    for y in range(h):
        py = y0 + y
        if py < 0:
            continue
        row = py * page_w
        for x in range(w):
            px = x0 + x
            if px < 0:
                continue
            a = alpha[y * w + x]
            if not a:
                continue
            if not aa:
                a = 255 if a >= threshold else 0
                if not a:
                    continue
            i = (row + px) * 4
            if a == 255:
                page[i] = r
                page[i + 1] = g
                page[i + 2] = b
                page[i + 3] = 255
            else:
                page[i] = (page[i] * (255 - a) + r * a) // 255
                page[i + 1] = (page[i + 1] * (255 - a) + g * a) // 255
                page[i + 2] = (page[i + 2] * (255 - a) + b * a) // 255
                page[i + 3] = 255


def fill(page_w, page, x0, y0, w, h, color):
    r, g, b = color
    for y in range(y0, y0 + h):
        row = y * page_w
        for x in range(x0, x0 + w):
            i = (row + x) * 4
            page[i] = r
            page[i + 1] = g
            page[i + 2] = b
            page[i + 3] = 255


if __name__ == "__main__":
    for px in (10, 11, 12, 13, 14, 16):
        for face in ("SimSun", "Microsoft YaHei", "NSimSun"):
            w, h, a, top = render_line("请回答我，研究所的大家都很想你。", px, face=face, aa=False)
            print(px, face, "w=%d h=%d top=%d" % (w, h, top))
