# -*- coding: utf-8 -*-
import codecs, glob

TL = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/tl/chinese/"
olds = set()
for fn in glob.glob(TL + "*.rpy"):
    for line in codecs.open(fn, "r", "utf-8", "replace"):
        line = line.strip()
        if line.startswith(u'old "'):
            olds.add(line[5:-1])

names = [x.strip() for x in codecs.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/story_names.txt", "r", "utf-8").read().split(u"\n") if x.strip()]
missing_story = [n for n in names if (u"Story " + n) not in olds]
missing_plain = [n for n in names if n not in olds]
print("total", len(names), "missing 'Story X'", len(missing_story), "missing plain", len(missing_plain))
out = codecs.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/story_missing.txt", "w", "utf-8")
out.write(u"\n".join(u"STORY\t" + n for n in missing_story) + u"\n" + u"\n".join(u"PLAIN\t" + n for n in missing_plain))
out.close()
