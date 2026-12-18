# -*- coding: utf-8 -*-
# 组装报纸译文为 translate chinese strings 文件。
import codecs, glob, io, json, os

BASE = r"__WORKSPACE__/scheherazade_cn/data/"
TL = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/tl/chinese/"
OUT = BASE + "tl/strings_news.rpy"

master = json.loads(io.open(BASE + "news_all.json", "rb").read().decode("utf-8"))
parts = {}
for fn in sorted(os.listdir(BASE + "nparts")):
    if fn.startswith("part_") and fn.endswith(".json"):
        parts.update(json.loads(io.open(BASE + "nparts/" + fn, "rb").read().decode("utf-8")))

olds = set()
for fn in glob.glob(TL + "*.rpy"):
    for line in codecs.open(fn, "r", "utf-8", "replace"):
        line = line.strip()
        if line.startswith(u'old "'):
            olds.add(line[5:-1])

def esc(s):
    s = s.replace(u"\\", u"\\\\")
    s = s.replace(u"\n", u"\\n")
    s = s.replace(u'"', u'\\"')
    return s

def norm(zh, en):
    # 源文没有字面反斜杠-n 时，把译者写的字面 \n 还原成真实换行
    if u"\\n" not in en and u"\\n" in zh:
        zh = zh.replace(u"\\n", u"\n")
    return zh

lines = [u"# -*- coding: utf-8 -*-", u"# 报纸文章正文。", u"", u"translate chinese strings:", u""]
n = 0
for k in sorted(master):
    en = master[k]
    zh = parts.get(k)
    if not zh:
        continue
    zh = norm(zh, en)
    key = esc(en)
    if key in olds:
        continue
    lines.append(u'    old "%s"' % key)
    lines.append(u'    new "%s"' % esc(zh))
    n += 1

d = os.path.dirname(OUT)
if not os.path.isdir(d):
    os.makedirs(d)
f = io.open(OUT, "wb")
f.write(u"\n".join(lines).encode("utf-8") + b"\n")
f.close()
print("pairs", n)
