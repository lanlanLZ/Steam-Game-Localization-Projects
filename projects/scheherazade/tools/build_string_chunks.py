# -*- coding: utf-8 -*-
"""Chunk the untranslated UI/menu strings for translation."""
import io, json, os, hashlib

BASE = r"__WORKSPACE__\cn_all"
S = os.path.join(BASE, "strings_missing.json")
CH = os.path.join(BASE, "schunks")
if not os.path.isdir(CH):
    os.makedirs(CH)

items = json.load(io.open(S, encoding="utf-8"))
CHUNK = 150
chunks = [items[i:i + CHUNK] for i in range(0, len(items), CHUNK)]
work = []
for i, group in enumerate(chunks):
    name = "schunk_%03d" % i
    payload = []
    for j, s in enumerate(group):
        payload.append({
            "n": j,
            "key": hashlib.md5(s["s"].encode("utf-8")).hexdigest()[:12],
            "file": s["file"],
            "text": s["s"],
        })
    open(os.path.join(CH, name + ".json"), "wb").write(
        json.dumps(payload, ensure_ascii=False, indent=0).encode("utf-8"))
    work.append({"chunk": name, "count": len(group), "chars": sum(len(s["s"]) for s in group)})

open(os.path.join(BASE, "swork.json"), "wb").write(
    json.dumps(work, ensure_ascii=False, indent=0).encode("utf-8"))
print("schunks=%d strings=%d chars=%d" % (len(work), len(items), sum(w["chars"] for w in work)))
