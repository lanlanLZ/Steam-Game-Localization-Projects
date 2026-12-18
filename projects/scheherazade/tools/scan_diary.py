# -*- coding: utf-8 -*-
import os, zlib, re

root = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
needle = b"Dear Diary"
hits = []
for dirpath, dirnames, filenames in os.walk(root):
    for fn in filenames:
        if not fn.endswith(".rpyc"):
            continue
        p = os.path.join(dirpath, fn)
        try:
            raw = open(p, "rb").read()
        except Exception:
            continue
        try:
            data = zlib.decompress(raw)
        except Exception:
            data = raw
        if needle in data:
            hits.append((p, len(data), data.find(needle)))
print("files_with=%d" % len(hits))
for p, n, i in hits[:10]:
    print(p, n, i)
