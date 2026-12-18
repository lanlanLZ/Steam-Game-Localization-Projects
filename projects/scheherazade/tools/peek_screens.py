# -*- coding: utf-8 -*-
import io, zlib, re, sys

p = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\screens.rpyc"
raw = open(p, "rb").read()
data = raw
try:
    data = zlib.decompress(raw)
    print("decompressed=%d" % len(data))
except Exception as e:
    print("no zlib: %r" % (e,))

for kw in [b"Dear Diary", b"journal", b"diary"]:
    idxs = [m.start() for m in re.finditer(re.escape(kw), data)][:6]
    print("%s hits=%d %s" % (kw, len(idxs), idxs))
    for i in idxs[:3]:
        print("   ", data[max(0, i - 200):i + 200])
