# -*- coding: utf-8 -*-
"""Extract Character(...) display names from every rpyc and list those without a translation."""
import io, os, re, zlib, json

GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
TL = os.path.join(GAME, "tl", "chinese")
OUT = r"__WORKSPACE__\scheherazade_cn\data\cn_dump\character_names.json"

char_re = re.compile(r"Character\(\s*(?:name\s*=\s*)?[u]?(['\"])(.*?)\1", re.S)
# also catch Character(u'...') with escapes
have = set()
old_re = re.compile(r'^\s*old\s+"(.*)"\s*$')
for fn in os.listdir(TL):
    if not fn.endswith(".rpy"):
        continue
    with io.open(os.path.join(TL, fn), "r", encoding="utf-8") as f:
        for line in f:
            m = old_re.match(line)
            if m:
                have.add(m.group(1).replace('\\"', '"'))

names = {}
for fn in sorted(os.listdir(GAME)):
    if not fn.endswith(".rpyc"):
        continue
    path = os.path.join(GAME, fn)
    try:
        raw = zlib.decompress(open(path, "rb").read())
    except Exception:
        continue
    try:
        text = raw.decode("utf-8")
    except Exception:
        text = raw.decode("latin-1")
    for m in char_re.finditer(text):
        name = m.group(2)
        if not name or len(name) > 60:
            continue
        if not re.search(r"[A-Za-z]", name):
            continue
        names.setdefault(name, set()).add(fn)

missing = sorted([n for n in names if n not in have])
data = {
    "total": len(names),
    "missing": missing,
    "sources": {n: sorted(v)[:3] for n, v in names.items()},
}
with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print("names=%d missing=%d" % (len(names), len(missing)))
for n in missing:
    print(" -", n)
