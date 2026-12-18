# -*- coding: utf-8 -*-
import glob, io, re, zlib, codecs

GAME = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/"
names = set()
for f in glob.glob(GAME + "*.rpyc"):
    try:
        raw = zlib.decompress(io.open(f, "rb").read())
    except Exception:
        continue
    r = raw.decode("utf-8", "replace")
    for m in re.finditer(r'InitiateStory\(\s*"([^"]+)"', r):
        names.add(m.group(1))
out = sorted(names)
f = codecs.open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/story_names.txt", "w", "utf-8")
f.write(u"\n".join(out))
f.close()
print("count", len(out))
