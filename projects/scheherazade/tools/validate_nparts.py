# -*- coding: utf-8 -*-
# 校验报纸译块：键集合、标记数、换行结构、CJK、ASCII 引号。
import codecs, io, json, os, re, sys

BASE = r"__WORKSPACE__/scheherazade_cn/data/"
master = json.loads(io.open(BASE + "news_all.json", "rb").read().decode("utf-8"))
parts = {}
for fn in sorted(os.listdir(BASE + "nparts")):
    if not fn.startswith("part_") or not fn.endswith(".json"):
        continue
    d = json.loads(io.open(BASE + "nparts/" + fn, "rb").read().decode("utf-8"))
    parts.update(d)

def nlcount(s):
    return s.count(u"\n") + s.count(u"\\n")

def tagcount(s, tag):
    return s.count(u"{%s" % tag)

bad = []
for k in sorted(master):
    if k not in parts:
        bad.append((k, "MISSING"))
        continue
    en, zh = master[k], parts[k]
    probs = []
    if not re.search(u"[\u4e00-\u9fff]", zh):
        probs.append("no-cjk")
    if u'"' in zh:
        probs.append("ascii-quote")
    for tag in ("i", "b", "color", "size", "image"):
        if tagcount(en, tag) != tagcount(zh, tag):
            probs.append("tag-%s %d/%d" % (tag, tagcount(en, tag), tagcount(zh, tag)))
    if nlcount(en) != nlcount(zh):
        probs.append("nl %d/%d" % (nlcount(en), nlcount(zh)))
    if probs:
        bad.append((k, ",".join(probs)))

io.open(BASE + "cn_dump/news_validate.txt", "wb").write(
    (u"total %d parts %d bad %d\n" % (len(master), len(parts), len(bad))
     + u"\n".join(u"%s\t%s" % (k, p) for k, p in bad)).encode("utf-8") + b"\n")
print("total", len(master), "parts", len(parts), "bad", len(bad))
for k, p in bad[:15]:
    print(k, p)
