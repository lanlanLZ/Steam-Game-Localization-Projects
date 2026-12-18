# -*- coding: utf-8 -*-
"""Validate translated part files against their chunks.

Checks per chunk:
  - part file exists
  - key set == chunk key set
  - no empty translations
  - tag multiset ({i},{/i},{b},{/b},{size=...},{/size},{w},{nw}) preserved
  - [var] placeholders preserved
  - newline count preserved
  - no ASCII double quote / backslash in translation
Writes cn_all/validate.txt and exits nonzero if any chunk fails.
"""
import io, json, os, glob, re, sys
from collections import Counter

BASE = r"__WORKSPACE__"
OUT = os.path.join(BASE, "cn_all")

work = json.load(io.open(os.path.join(OUT, "work.json"), encoding="utf-8"))
TAG = re.compile(r"\{(?:/?[a-zA-Z]+(?:=[^}]*)?)\}|\[[^\]]+\]")

def feats(s):
    tags = Counter(TAG.findall(s))
    return tags, s.count("\n")

fails = []
done = 0
for w in work:
    name = w["chunk"]
    cpath = os.path.join(OUT, "chunks", name + ".json")
    ppath = os.path.join(OUT, "parts", name.replace("chunk_", "part_") + ".json")
    if not os.path.exists(ppath):
        continue
    chunk = json.load(io.open(cpath, encoding="utf-8"))
    part = json.load(io.open(ppath, encoding="utf-8"))
    done += 1
    want = set(c["key"] for c in chunk)
    got = set(part.keys())
    if want != got:
        fails.append((name, "keys missing=%d extra=%d" % (len(want - got), len(got - want))))
        continue
    for c in chunk:
        zh = part[c["key"]]
        if not zh.strip():
            fails.append((name, "empty n=%d" % c["n"]))
            break
        ts, tn = feats(c["text"])
        zs, zn = feats(zh)
        if ts != zs:
            fails.append((name, "tags n=%d %r vs %r" % (c["n"], ts, zs)))
            break
        if tn != zn:
            fails.append((name, "newlines n=%d %d vs %d" % (c["n"], tn, zn)))
            break
        if '"' in zh or "\\" in zh:
            fails.append((name, "quote/backslash n=%d" % c["n"]))
            break

lines = ["parts_done=%d/%d fails=%d" % (done, len(work), len(fails))]
lines += ["FAIL %s: %s" % f for f in fails]
io.open(os.path.join(OUT, "validate.txt"), "w", encoding="utf-8").write(u"\n".join(lines) + u"\n")
print("\n".join(lines[:40]))
sys.exit(1 if fails else 0)
