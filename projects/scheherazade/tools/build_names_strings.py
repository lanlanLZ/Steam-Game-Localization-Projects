# -*- coding: utf-8 -*-
"""Emit translate chinese strings for every missing character name."""
import io, json, os, re

BASE = r"__WORKSPACE__\scheherazade_cn"
TL = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
OUT = os.path.join(BASE, "data", "tl", "strings_names_all.rpy")

have = set()
old_re = re.compile(r'^\s*old\s+"(.*)"\s*$')
for fn in os.listdir(TL):
    if not fn.endswith(".rpy"):
        continue
    for line in io.open(os.path.join(TL, fn), "r", encoding="utf-8"):
        m = old_re.match(line)
        if m:
            have.add(m.group(1).replace('\\"', '"'))


def fix(name):
    """Repair escaped quotes and double-encoded utf-8 seen in rpyc-extracted strings."""
    name = name.replace("\\'", "'").replace('\\"', '"')
    try:
        cand = name.encode("latin-1").decode("utf-8")
        if cand != name:
            return cand
    except Exception:
        pass
    return name


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


names = json.load(io.open(os.path.join(BASE, "data", "cn_dump", "names_todo.json"), "r", encoding="utf-8"))
amap = json.load(io.open(os.path.join(BASE, "data", "names_map.json"), "r", encoding="utf-8"))

pairs = []
missing = []
for raw in names:
    key = fix(raw)
    zh = amap.get(key) or amap.get(raw)
    if not zh:
        missing.append(key)
        continue
    if key in have:
        continue
    pairs.append((key, zh))

# extra lines that are not part of the dump / character tables
extra = json.load(io.open(os.path.join(BASE, "data", "extra_say.json"), "r", encoding="utf-8"))
for en, zh in extra.items():
    if en not in have:
        pairs.append((en, zh))

pairs.sort(key=lambda p: p[0].lower())
dedup = []
seen = set()
for en, zh in pairs:
    if en in seen:
        continue
    seen.add(en)
    dedup.append((en, zh))
pairs = dedup

buf = ["# Character names and one-off speaker names", "translate chinese strings:", ""]
for en, zh in pairs:
    buf.append('    old "%s"' % esc(en))
    buf.append('    new "%s"' % esc(zh))
    buf.append("")

io.open(OUT, "wb").write(u"\n".join(buf).encode("utf-8"))

print("pairs=%d missing=%d" % (len(pairs), len(missing)))
for m in missing:
    print("  MISS", m.encode("utf-8"))
