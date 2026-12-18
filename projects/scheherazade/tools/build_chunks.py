# -*- coding: utf-8 -*-
"""Build translation chunks for the full game.

Reads cn_all/blocks.json + uniq.json, skips blocks already translated
(id present in game/tl/chinese/*.rpy), then writes:
  cn_all/chunks/chunk_XXX.json : [{n, key, who, file, text}]
  cn_all/work.json             : index of all chunks
"""
import io, json, os, re, glob, hashlib
from collections import OrderedDict

BASE = r"__WORKSPACE__"
OUT = os.path.join(BASE, "cn_all")
CH = os.path.join(OUT, "chunks")
if not os.path.isdir(CH):
    os.makedirs(CH)

GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"

covered = set()
pat = re.compile(ur"^translate\s+chinese\s+([A-Za-z0-9_]+)\s*:")
for p in glob.glob(os.path.join(GAME, "tl", "chinese", "*.rpy")):
    for line in io.open(p, encoding="utf-8"):
        m = pat.match(line)
        if m:
            covered.add(m.group(1))

blocks = json.load(io.open(os.path.join(OUT, "blocks.json"), encoding="utf-8"))

todo = [b for b in blocks if b["id"] not in covered]
print("total=%d covered=%d todo=%d" % (len(blocks), len(covered), len(todo)))

CHUNK = 200
chunks = []
cur = []
idx = 0
for b in todo:
    cur.append(b)
    if len(cur) >= CHUNK:
        chunks.append(cur)
        cur = []
if cur:
    chunks.append(cur)

work = []
for i, items in enumerate(chunks):
    name = "chunk_%03d" % i
    payload = []
    for j, b in enumerate(items):
        payload.append({
            "n": j,
            "key": hashlib.md5(b["text"].encode("utf-8")).hexdigest()[:12],
            "who": b["who"],
            "file": b["file"],
            "text": b["text"],
        })
    path = os.path.join(CH, name + ".json")
    open(path, "wb").write(json.dumps(payload, ensure_ascii=False, indent=0).encode("utf-8"))
    work.append({"chunk": name, "count": len(items), "chars": sum(len(b["text"]) for b in items)})

open(os.path.join(OUT, "work.json"), "wb").write(json.dumps(work, ensure_ascii=False, indent=0).encode("utf-8"))
print("chunks=%d chars=%d" % (len(work), sum(w["chars"] for w in work)))
