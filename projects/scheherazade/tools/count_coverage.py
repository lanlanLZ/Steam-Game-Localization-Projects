# -*- coding: utf-8 -*-
# 统计：dump 里 44,898 个块，有多少在已安装 tl 里有对应 id。
import codecs, glob, io, json, re

GAME = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
TL = GAME + "tl/chinese/"

ids = set()
for fn in glob.glob(TL + "*.rpy"):
    for line in codecs.open(fn, "r", "utf-8", "replace"):
        m = re.match(r'^translate chinese ([A-Za-z0-9_]+):', line)
        if m:
            ids.add(m.group(1))

dump = json.loads(io.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/dump.json", "rb").read().decode("utf-8"))
blk = []
for f in dump["files"]:
    for b in f["blocks"]:
        blk.append(b["id"])

have = [b for b in blk if b in ids]
print("dump_blocks", len(blk), "tl_blocks", len(ids), "matched", len(have), "missing", len(blk) - len(have))
