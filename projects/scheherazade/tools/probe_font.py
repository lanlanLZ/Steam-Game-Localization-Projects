# -*- coding: utf-8 -*-
"""Probe: can the bundled SDL_ttf/FreeType rasterize CJK glyphs?"""
import os, sys, traceback

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

FONTS = [
    (u"__LOCAL_PATH__", u"NotoSansSC-VF"),
    (u"__LOCAL_PATH__", u"NotoSerifSC-VF"),
    (u"__LOCAL_PATH__", u"Deng"),
    (u"__LOCAL_PATH__", u"msyh.ttc"),
]

pygame.init()
pygame.font.init()

out = sys.argv[1]
if not os.path.isdir(out):
    os.makedirs(out)

text = u"\u6c49\u5316\u6d4b\u8bd5\uff1a\u4f60\u597d\uff0c\u4e16\u754c\uff01ABC 123"

for path, name in FONTS:
    try:
        f = pygame.font.Font(path, 32)
        surf = f.render(text, True, (0, 0, 0), (255, 255, 255))
        pygame.image.save(surf, os.path.join(out, "font_%s.png" % name))
        raw = bytearray(pygame.image.tostring(surf, "RGB"))
        dark = sum(1 for i in range(0, len(raw), 3) if raw[i] + raw[i+1] + raw[i+2] < 300)
        print("OK  %-18s size=%dx%d darkpx=%d asc=%d h=%d" % (name, surf.get_width(), surf.get_height(), dark, f.get_ascent(), f.get_height()))
        # also test bold-ish flag
        f2 = pygame.font.Font(path, 26)
        f2.set_bold(True)
        s2 = f2.render(text, True, (0, 0, 0), (255, 255, 255))
        pygame.image.save(s2, os.path.join(out, "font_%s_bold.png" % name))
        print("OK  %-18s bold size=%dx%d" % (name, s2.get_width(), s2.get_height()))
    except Exception:
        print("FAIL %-18s %s" % (name, traceback.format_exc().replace("\n", " | ")[:300]))
