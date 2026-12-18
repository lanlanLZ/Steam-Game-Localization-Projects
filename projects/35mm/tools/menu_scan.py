import json, re
data = json.load(open(r"__PROJECT_ROOT__/03_素材与数据/35mm_analysis/strings_all.json", encoding="utf-8"))
print(type(data), len(data))
keys = ["continue","setting","exit","language","menu","pause","resume","quit","option","resolution","subtitle","new game","load","save game","button","knopka","start game","back","about","credits"]
pat = re.compile("|".join(keys), re.I)
hits = []
for fname, items in data.items():
    for it in items:
        t = it.get("text", "")
        if len(t) > 60:
            continue
        if pat.search(t):
            hits.append((fname, it.get("pos"), t))
print("hits", len(hits))
seen = {}
for f, p, t in hits:
    seen.setdefault(t, 0)
    seen[t] += 1
for t, n in sorted(seen.items(), key=lambda x: -x[1])[:120]:
    print("%4d  %r" % (n, t))
