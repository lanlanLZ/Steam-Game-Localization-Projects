import json
runs = json.load(open(r"__WORKSPACE__\vermintide2_cn\runs.json", encoding="utf-8"))
# group same as before
blocks=[]; cur=[]
for r in runs:
    if not cur: cur=[r]; continue
    if abs(r["count"]-cur[0]["count"])<=1 and r["start"]>cur[-1]["end"]: cur.append(r)
    else: blocks.append(cur); cur=[r]
if cur: blocks.append(cur)
print("blocks", len(blocks))
for i,b in enumerate(blocks):
    has_en = any(x["ascii"]>=0.97 and not x["cjk"] for x in b)
    has_zh = any(x["cjk"] for x in b)
    if not (has_en and has_zh):
        print(i, "counts", [x["count"] for x in b], "ascii", [x["ascii"] for x in b], "cjk", [x["cjk"] for x in b])
