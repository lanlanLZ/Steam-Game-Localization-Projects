# -*- coding: utf-8 -*-
import io, json, re
p1 = r"__WORKSPACE__\cn_dump\missing_rest.txt"
p2 = r"__WORKSPACE__\scheherazade_cn\data\strings\cn_seen_strings2.json"
rest = set(l.rstrip("\n") for l in io.open(p1, encoding="utf-8") if l.strip())
d = json.load(io.open(p2, encoding="utf-8"))
keys = set(d.keys())
print("rest", len(rest), "json", len(keys))
print("missing keys:", len(rest - keys))
print("extra keys:", len(keys - rest))
for k in list(rest - keys)[:10]:
    print("  MISS", repr(k[:70]))
for k in list(keys - rest)[:10]:
    print("  EXTRA", repr(k[:70]))
bad = 0
tagre = re.compile(ur"\{/?[a-z]+(=[^}]*)?\}")
for k, v in d.items():
    if not isinstance(v, unicode) or not v.strip():
        print("  EMPTY", repr(k[:50])); bad += 1; continue
    if tagre.findall(k) != tagre.findall(v):
        print("  TAGDIFF", repr(k[:40]), tagre.findall(k), tagre.findall(v)); bad += 1
print("bad", bad)
