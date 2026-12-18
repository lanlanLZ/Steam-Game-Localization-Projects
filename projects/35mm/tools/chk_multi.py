import json
HITS = json.load(open(r"__PROJECT_ROOT__\04_工具\en_hits2.json", encoding="utf-8"))
g = {}
for h in HITS:
    g.setdefault((h["file"], h["obj"][0], h["obj"][1]), []).append(h)
multi = {k: v for k, v in g.items() if len(v) > 1}
print("multi groups:", len(multi))
for k, v in multi.items():
    if k[2] == 132:
        print("CLASS132 MULTI", k, [repr(x["raw"][:30]) for x in v])
