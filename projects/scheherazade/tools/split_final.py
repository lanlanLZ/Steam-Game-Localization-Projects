# -*- coding: utf-8 -*-
"""Split the remaining missing English strings into JSON chunks for translation."""
import io, os, json, hashlib

BASE = r"__WORKSPACE__\cn_all"
src = os.path.join(BASE, "..", "cn_dump", "missing_rest.txt")

items = []
seen = set()
for line in io.open(src, encoding="utf-8"):
    s = line.rstrip(u"\r\n")
    if not s.strip():
        continue
    if s in seen:
        continue
    seen.add(s)
    items.append({
        "key": hashlib.md5(s.encode("utf-8")).hexdigest()[:12],
        "text": s,
    })

print("items=%d" % len(items))
outdir = os.path.join(BASE, "fchunks")
if not os.path.isdir(outdir):
    os.makedirs(outdir)

per = 130
n = 0
for i in range(0, len(items), per):
    part = items[i:i + per]
    p = os.path.join(outdir, "fchunk_%03d.json" % n)
    open(p, "wb").write(json.dumps(part, ensure_ascii=False, indent=1).encode("utf-8"))
    n += 1
print("chunks=%d" % n)
