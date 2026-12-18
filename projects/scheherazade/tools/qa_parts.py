# -*- coding: utf-8 -*-
"""QA pass: find suspicious translations in parts."""
import io, json, glob, re, os

BASE = r"__WORKSPACE__\cn_all"
cjk = re.compile(u"[\u4e00-\u9fff]")
issues = []

chunk_by_key = {}
for p in glob.glob(os.path.join(BASE, "chunks", "*.json")):
    for c in json.load(io.open(p, encoding="utf-8")):
        chunk_by_key[c["key"]] = c["text"]

for p in sorted(glob.glob(os.path.join(BASE, "parts", "*.json"))):
    d = json.load(io.open(p, encoding="utf-8"))
    for k, v in d.items():
        src = chunk_by_key.get(k, u"")
        if not cjk.search(v) and cjk.search(src):
            issues.append((os.path.basename(p), k, "no_cjk", src[:60], v[:60]))
        elif v.strip() == src.strip() and cjk.search(src):
            issues.append((os.path.basename(p), k, "same", src[:60], v[:60]))
        elif len(v) > len(src) * 3 + 40:
            issues.append((os.path.basename(p), k, "too_long", src[:50], v[:50]))
        elif re.search(u"[A-Za-z]{4,}", v) and not re.search(u"[A-Za-z]{4,}", src):
            issues.append((os.path.basename(p), k, "added_latin", src[:50], v[:50]))

with io.open(os.path.join(BASE, "qa.txt"), "w", encoding="utf-8") as fh:
    fh.write(u"issues=%d\n" % len(issues))
    for it in issues[:200]:
        fh.write(u" | ".join(it) + u"\n")
print("issues=%d" % len(issues))
