import json
rows=[]
with open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/pc_to_ns_map.tsv",encoding="utf-8") as f:
    hdr=f.readline().rstrip("\n").split("\t")
    for line in f:
        p=line.rstrip("\n").split("\t")
        if len(p)>=11: rows.append(dict(zip(hdr,p)))
blocks=json.load(open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/ns_blocks.json",encoding="utf-8"))
use={}
for r in rows:
    if r["status"]!="none" and r["ns_section"]:
        use[(r["ns_section"],r["ns_block"])]=(r["pc_id"],r["ratio"])
print("=== OtherText (all 34) ===")
for i,b in enumerate(blocks):
    if b["section"]=="OtherText":
        u=use.get((b["section"],str(b["block"])))
        print("NS%d %s/%s used_by=%s EN=%r ZH=%r" % (i,b["section"],b["block"],u, b["en"][:120], b["zh"][:120]))
print()
print("=== Mail (all) with used flag ===")
for i,b in enumerate(blocks):
    if b["section"]=="Mail":
        u=use.get((b["section"],str(b["block"])))
        print("NS%d %s/%s used_by=%s EN=%r" % (i,b["section"],b["block"],u, b["en"][:90]))
