# -*- coding: utf-8 -*-
"""从 stats.rpyc 解压出的源码里抽取字符串字面量，供人工筛选翻译。"""
import io
import re
import zlib

SRC = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\stats.rpyc"
OUT = r"__WORKSPACE__\scheherazade_cn\data\cn_dump\stats_literals.txt"

raw = io.open(SRC, "rb").read()
data = zlib.decompress(raw)

try:
    text = data.decode("utf-8")
except Exception:
    text = data.decode("latin-1")

lits = re.findall(r'u?"((?:[^"\\]|\\.)*)"', text)
seen = []
seen_set = set()
for s in lits:
    if s in seen_set:
        continue
    seen_set.add(s)
    seen.append(s)

with io.open(OUT, "w", encoding="utf-8") as f:
    for s in seen:
        if len(s) < 2:
            continue
        f.write(s.replace("\n", " ") + "\n")

print("literals=%d -> %s" % (len(seen), OUT))
