# -*- coding: utf-8 -*-
import zlib, io
base = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
raw = zlib.decompress(io.open(base + "egypt_map.rpyc", "rb").read()).decode("utf-8", "replace")
i = raw.find("Don't Climb the Pyramids")
io.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/ctx_pyramids.txt", "w", encoding="utf-8").write(
    raw[max(0, i - 1200):i + 800])
j = raw.find("Pyramid")
print("found", i, j)
