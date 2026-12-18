# -*- coding: utf-8 -*-
import zlib, io, re

base = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
raw = zlib.decompress(io.open(base + "action_finder.rpyc", "rb").read()).decode("utf-8", "replace")
out = []
for m in re.finditer(u"tooltip", raw):
    s = max(0, m.start() - 700)
    out.append(raw[s:m.start() + 700])
with io.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/action_finder_tooltip.txt", "w", encoding="utf-8") as f:
    f.write(u"\n\n########\n\n".join(out[:6]))
print("hits", len(out))
