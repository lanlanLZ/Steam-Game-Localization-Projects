# -*- coding: utf-8 -*-
import zlib, io, re

base = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
raw = zlib.decompress(io.open(base + "action_finder.rpyc", "rb").read()).decode("utf-8", "replace")
# 提取可读的源码片段
texts = re.findall(r"class \w+:.*?(?=\n\n\n|\Z)", raw, re.S)
io.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/action_finder_src.txt", "w", encoding="utf-8").write(
    u"\n\n".join(texts))
i = raw.find(u'"* "')
print("star idx", i)
print(repr(raw[max(0, i - 600):i + 600]).encode("utf-8", "replace"))
