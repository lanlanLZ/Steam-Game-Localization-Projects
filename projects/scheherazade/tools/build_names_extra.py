# -*- coding: utf-8 -*-
import codecs, glob, io

TL = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/tl/chinese/"
OUT = r"__WORKSPACE__/scheherazade_cn/data/tl/strings_names_extra.rpy"

MAP = {
    u"Intimidating Australian": u"吓人的澳大利亚人",
    u"Moe": u"莫",
    u"Owney Madden": u"奥尼·马登",
    u"Professor Nigel Hemsworth": u"奈杰尔·赫姆斯沃思教授",
    u"Professor Thomas Blake": u"托马斯·布莱克教授",
    u"Robertson": u"罗伯逊",
    u"Rosa": u"罗莎",
    u"Threatening Man": u"威胁男子",
    u"Waitress": u"女侍者",
}

olds = set()
for fn in glob.glob(TL + "*.rpy"):
    for line in codecs.open(fn, "r", "utf-8", "replace"):
        line = line.strip()
        if line.startswith(u'old "'):
            olds.add(line[5:-1])

lines = [u"# -*- coding: utf-8 -*-", u"# 角色名补充。", u"", u"translate chinese strings:", u""]
n = 0
for en, zh in sorted(MAP.items()):
    if en in olds:
        continue
    lines.append(u'    old "%s"' % en)
    lines.append(u'    new "%s"' % zh)
    n += 1
f = io.open(OUT, "wb")
f.write(u"\n".join(lines).encode("utf-8") + b"\n")
f.close()
print("pairs", n)
