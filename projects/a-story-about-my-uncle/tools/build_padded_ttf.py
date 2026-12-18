# -*- coding: utf-8 -*-
"""Pad an existing TTF so that glyph index == (unicode - 0x20).

usage: python build_padded_ttf.py <in.ttf> <out.ttf> [lastCodeHex]
"""
import copy, sys
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

FIRST = 0x20
LAST = 0x9FFF


def main(src, dst, last=LAST):
    f = TTFont(src)
    cmap = f.getBestCmap()
    glyf = f['glyf']
    hmtx = f['hmtx']

    real = {}
    for code, gname in cmap.items():
        if FIRST <= code <= last and gname in glyf.glyphs:
            real[code - FIRST] = gname
    print('real slots', len(real))

    count = last - FIRST + 1
    names = ['g%05X' % (FIRST + i) for i in range(count)]

    glyphs, metrics = {}, {}
    for i, name in enumerate(names):
        src_name = real.get(i)
        if src_name is not None:
            glyphs[name] = glyf[src_name]
            metrics[name] = hmtx.metrics.get(src_name, (1000, 0))
        else:
            glyphs[name] = Glyph()
            metrics[name] = (1000, 0)
    glyf.glyphs = glyphs
    hmtx.metrics = metrics
    f.setGlyphOrder(names)
    f['maxp'].numGlyphs = len(names)
    f['head'].indexToLocFormat = 1

    sub = CmapSubtable.newSubtable(4)
    sub.platformID, sub.platEncID, sub.language = 3, 1, 0
    sub.cmap = {FIRST + i: names[i] for i in range(count)}
    f['cmap'].tables = [sub]
    f.save(dst)
    print('wrote', dst, 'glyphs', len(names))


if __name__ == '__main__':
    lm = int(sys.argv[3], 16) if len(sys.argv) > 3 else LAST
    main(sys.argv[1], sys.argv[2], lm)
