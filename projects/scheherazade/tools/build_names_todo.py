# -*- coding: utf-8 -*-
"""Union of Character() names and inline `who` names, minus what already has a translation."""
import io, json, os, re

BASE = r"__WORKSPACE__\scheherazade_cn"
TL = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"

have = set()
old_re = re.compile(r'^\s*old\s+"(.*)"\s*$')
for fn in os.listdir(TL):
    if not fn.endswith(".rpy"):
        continue
    for line in io.open(os.path.join(TL, fn), "r", encoding="utf-8"):
        m = old_re.match(line)
        if m:
            have.add(m.group(1).replace('\\"', '"'))

chars = json.load(io.open(os.path.join(BASE, "data", "cn_dump", "character_names.json"), "r", encoding="utf-8"))
names = set(chars["missing"])

blocks = json.load(io.open(os.path.join(BASE, "data", "cn_all", "blocks.json"), "r", encoding="utf-8"))
inline = 0
for b in blocks:
    who = (b.get("who") or "").strip()
    if len(who) >= 2 and who[0] in "'\"" and who[-1] == who[0]:
        name = who[1:-1]
        if re.search(r"[A-Za-z]", name) and name not in have:
            names.add(name)
            inline += 1

todo = sorted(n for n in names if n not in have)
print("have=%d char_missing=%d inline=%d todo=%d" % (len(have), len(chars["missing"]), inline, len(todo)))
out = os.path.join(BASE, "data", "cn_dump", "names_todo.json")
io.open(out, "wb").write(json.dumps(todo, ensure_ascii=False, indent=0).encode("utf-8"))
for n in todo:
    print(" -", n.encode("utf-8"))
