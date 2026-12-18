# -*- coding: utf-8 -*-
import glob, io, os, re, zlib, codecs, json

GAME = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
TL = GAME + "tl/chinese/"

# stats.rpyc 里的 Statistics("名称","说明")
raw = zlib.decompress(io.open(GAME + "stats.rpyc", "rb").read()).decode("utf-8", "replace")
names = set(re.findall(r'Statistics\(\s*"([^"]+)"', raw))

# 悬浮框/卡面里出现的技能名（ObstacleChoice 第一个参数）
for fn in glob.glob(GAME + "*.rpyc"):
    try:
        r = zlib.decompress(io.open(fn, "rb").read()).decode("utf-8", "replace")
    except Exception:
        continue
    for m in re.finditer(r'ObstacleChoice\(\s*"([^"]+)"', r):
        names.add(m.group(1))

olds = set()
for fn in glob.glob(TL + "*.rpy"):
    for line in codecs.open(fn, encoding="utf-8", errors="replace"):
        line = line.strip()
        if line.startswith(u'old "'):
            olds.add(line[5:-1])

missing = sorted(n for n in names if n not in olds)
print("names", len(names), "missing", len(missing))
print(json.dumps(missing, ensure_ascii=False, indent=1).encode("utf-8"))
