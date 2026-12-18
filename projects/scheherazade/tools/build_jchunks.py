# encoding: utf-8
"""Split journal strings into translation chunks of N entries each."""
import io, json, os, sys

ROOT = r"__WORKSPACE__\scheherazade_cn"
SRC = os.path.join(ROOT, "data", "cn_dump", "journal_missing.json")
OUT = os.path.join(ROOT, "data", "jchunks")
PER = int(sys.argv[1]) if len(sys.argv) > 1 else 60

d = json.load(io.open(SRC, "rb"))
if not os.path.isdir(OUT):
    os.makedirs(OUT)

chunks = [d[i:i + PER] for i in range(0, len(d), PER)]
for i, c in enumerate(chunks):
    name = "jchunk_%03d.json" % i
    io.open(os.path.join(OUT, name), "wb").write(json.dumps(c, ensure_ascii=False, indent=1).encode("utf-8"))

meta = {"total": len(d), "chunks": len(chunks), "per": PER}
io.open(os.path.join(OUT, "work.json"), "wb").write(json.dumps(meta, ensure_ascii=False).encode("utf-8"))
print(json.dumps(meta))
