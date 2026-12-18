# -*- coding: utf-8 -*-
# 把报纸正文切成若干块，供翻译 agent 使用；键是全局编号，另存 master 便于回填。
import codecs, io, json, os

SRC = r"__WORKSPACE__/scheherazade_cn/data/cn_dump/news_missing.txt"
BASE = r"__WORKSPACE__/scheherazade_cn/data/"
PER = 10

data = codecs.open(SRC, "r", "utf-8").read()
items = [x for x in data.split(u"\n=====\n") if x.strip()]

master = {}
for i, t in enumerate(items):
    master["%03d" % i] = t

f = io.open(BASE + "news_all.json", "wb")
f.write(json.dumps(master, ensure_ascii=False, indent=1).encode("utf-8"))
f.close()

OUT = BASE + "nchunks/"
if not os.path.isdir(OUT):
    os.makedirs(OUT)

n = 0
keys = sorted(master)
for i in range(0, len(keys), PER):
    part = keys[i:i + PER]
    payload = {k: master[k] for k in part}
    f = io.open(OUT + "nchunk_%03d.json" % (i // PER), "wb")
    f.write(json.dumps(payload, ensure_ascii=False, indent=1).encode("utf-8"))
    f.close()
    n += 1
print("chunks", n, "items", len(items))
