# -*- coding: utf-8 -*-
"""Collect action-name candidates from tooltips and see which lack a translation."""
import io, json, os, re, sys

BASE = r"__WORKSPACE__\scheherazade_cn"
DUMP = os.path.join(BASE, "data", "cn_dump")
TLDIR = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"

old_re = re.compile(r'^\s*old\s+"(.*)"\s*$')
have = set()
for name in os.listdir(TLDIR):
    if not name.endswith(".rpy"):
        continue
    for line in io.open(os.path.join(TLDIR, name), "r", encoding="utf-8"):
        m = old_re.match(line)
        if m:
            raw = m.group(1)
            try:
                have.add(raw.replace('\\"', '"').replace("\\\\", "\\"))
            except Exception:
                pass

def load(name):
    with io.open(os.path.join(DUMP, name), "r", encoding="utf-8") as f:
        return json.load(f)

tooltips = load("code_strings.json")
actions = load("action_strings.json")

cand = set()
for s in tooltips:
    for line in s.split("\n"):
        line = line.strip()
        line = re.sub(r"^\{[^{}]+\}", "", line)
        line = re.sub(r"\{[^{}]+\}$", "", line)
        line = line.strip()
        if line.startswith("* "):
            cand.add(line[2:].strip())

for a in actions:
    cand.add(a.strip())

missing = sorted([c for c in cand if c and c not in have and not any(ord(ch) > 127 for ch in c)])
print("cand=%d missing=%d" % (len(cand), len(missing)))
out = os.path.join(DUMP, "action_missing2.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(missing, f, ensure_ascii=False, indent=0)
print(out)
for m in missing[:25]:
    print(" -", m)
