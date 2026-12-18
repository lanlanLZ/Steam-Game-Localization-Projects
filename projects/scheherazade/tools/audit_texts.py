# -*- coding: utf-8 -*-
# 统计：ShowNewspaper 文本 / Character 名字 / 技能名 的翻译覆盖
import codecs, glob, io, re, zlib

GAME = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
TL = GAME + "tl/chinese/"
OUT = r"__WORKSPACE__/scheherazade_cn/data/cn_dump/"

olds = set()
for fn in glob.glob(TL + "*.rpy"):
    for line in codecs.open(fn, "r", "utf-8", "replace"):
        line = line.strip()
        if line.startswith(u'old "'):
            olds.add(line[5:-1])

news = []
chars = set()
skills = set()
for fn in glob.glob(GAME + "*.rpyc"):
    if "zz_cn" in fn:
        continue
    try:
        r = zlib.decompress(io.open(fn, "rb").read()).decode("utf-8", "replace")
    except Exception:
        continue
    for m in re.finditer(r'ShowNewspaper\(\s*"([^"]*)"\s*,\s*"((?:[^"\\]|\\.)*)"', r):
        news.append((m.group(1), m.group(2)))
    for m in re.finditer(r'Character\(\s*"([^"]{1,40})"', r):
        chars.add(m.group(1))
    for m in re.finditer(r'Statistics\(\s*"([^"]+)"', r):
        skills.add(m.group(1))
    for m in re.finditer(r'ObstacleChoice\(\s*"([^"]+)"', r):
        skills.add(m.group(1))

seen = set()
uniq_news = []
for nid, txt in news:
    if txt in seen:
        continue
    seen.add(txt)
    uniq_news.append(txt)

missing_news = [t for t in uniq_news if t not in olds]
missing_chars = sorted(c for c in chars if c not in olds)
missing_skills = sorted(s for s in skills if s not in olds)

print("news_total", len(news), "uniq", len(uniq_news), "missing", len(missing_news))
print("chars", len(chars), "missing", len(missing_chars))
print("skills", len(skills), "missing", len(missing_skills))

f = codecs.open(OUT + "news_missing.txt", "w", "utf-8")
f.write(u"\n=====\n".join(missing_news))
f.close()

f = codecs.open(OUT + "chars_missing.txt", "w", "utf-8")
f.write(u"\n".join(missing_chars))
f.close()

f = codecs.open(OUT + "skills_missing.txt", "w", "utf-8")
f.write(u"\n".join(missing_skills))
f.close()
