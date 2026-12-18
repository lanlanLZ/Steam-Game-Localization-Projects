# -*- coding: utf-8 -*-
# Render the same sample at several weights/sizes and report ink coverage.
import os, sys, json
import pygame

OUT = sys.argv[1]
FONTS = [
    (u"VF400", u"__LOCAL_PATH__"),
    (u"W500", u"__WORKSPACE__/scheherazade_cn/data/fonts/cn_w500.ttf"),
    (u"W600", u"__WORKSPACE__/scheherazade_cn/data/fonts/cn_w600.ttf"),
    (u"W700", u"__WORKSPACE__/scheherazade_cn/data/fonts/cn_w700.ttf"),
]
SAMPLE = u"\u6469\u7236\u7684\u5192\u9669\uff1a\u4f60\u597d\uff0c\u4e16\u754c\uff01ABC 123"
SIZES = [16, 22, 30]

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
pygame.init()
pygame.font.init()
rows = []
for name, path in FONTS:
    for size in SIZES:
        f = pygame.font.Font(path, size)
        surf = f.render(SAMPLE, True, (255, 255, 255))
        data = pygame.image.tostring(surf, "RGBA")
        dark = 0
        for i in range(3, len(data), 4):
            if data[i] > 40:
                dark += 1
        fn = os.path.join(OUT, "w_%s_%d.png" % (name, size))
        pygame.image.save(surf, fn)
        rows.append({"font": name, "size": size, "w": surf.get_width(), "h": surf.get_height(), "ink": dark})
print(json.dumps(rows, ensure_ascii=False))
