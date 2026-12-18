# -*- coding: utf-8 -*-
"""对照 tl 目录，找出 stats.rpyc 里仍没有译文的人读字符串。"""
import io
import os
import re

TLDIR = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
SRC = r"__WORKSPACE__\scheherazade_cn\data\cn_dump\stats_literals.txt"
OUT = r"__WORKSPACE__\scheherazade_cn\data\cn_dump\stats_missing.txt"

SKIP_PAT = re.compile(
    r"^[a-z_]+$|^[A-Z]{1,3}$|^_?(low|med|high)$|^[0-9]+$|^Dream of ",
    re.I,
)

olds = set()
for name in os.listdir(TLDIR):
    if not name.endswith(".rpy"):
        continue
    for line in io.open(os.path.join(TLDIR, name), "r", encoding="utf-8"):
        m = re.match(u'^\\s*old "(.*)"\\s*$', line)
        if m:
            olds.add(m.group(1).replace(u'\\\\"', u'"').replace(u"\\\\", u"\\"))

missing = []
total = 0
for line in io.open(SRC, "r", encoding="utf-8"):
    s = line.rstrip(u"\n")
    if not s or len(s) < 3:
        continue
    if SKIP_PAT.search(s):
        continue
    total += 1
    if s in olds:
        continue
    if s.strip() in olds:
        continue
    missing.append(s)

with io.open(OUT, "w", encoding="utf-8") as f:
    for s in missing:
        f.write(s + u"\n")

print("total=%d missing=%d -> %s" % (total, len(missing), OUT))
