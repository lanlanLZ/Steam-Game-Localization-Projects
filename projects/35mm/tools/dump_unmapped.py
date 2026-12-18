import json, re
MAP = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/pc_to_ns_map.tsv"
BLK = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/ns_blocks.json"
rows=[]
with open(MAP,encoding="utf-8") as f:
    hdr=f.readline().rstrip("\n").split("\t")
    for line in f:
        p=line.rstrip("\n").split("\t")
        if len(p)>=11: rows.append(dict(zip(hdr,p)))
blocks=json.load(open(BLK,encoding="utf-8"))
JUNK_HINT = re.compile(r"^(Particles|Mobile|UI|Legacy|Shader|Standard|Skybox|Sprites|Nature|FX|Water|Toon|Unlit|Hidden|Diffuse|VertexLit)\b")
CREDIT_HINT = re.compile(r"(Prokofiev|musopen|Sergei|Noskov|Sonata|No\.\s*\d|www\.|http|\.com|\.org|Copyright|\(c\)|®|™)", re.I)
def is_junk(r):
    t=r["pc_text"].strip()
    if r["category"]=="label" and " " not in t and len(t)<=6: return True
    if JUNK_HINT.match(t): return True
    if "/" in t and " " not in t: return True
    if CREDIT_HINT.search(t): return True
    if t in ("","-"): return True
    return False
real=[r for r in rows if r["status"]=="none" and not is_junk(r)]
used=set((r["ns_section"],r["ns_block"]) for r in rows if r["status"]!="none" and r["ns_section"])
unused=[(i,b) for i,b in enumerate(blocks) if (b["section"],str(b["block"])) not in used]
with open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/_unmapped_pc.txt","w",encoding="utf-8") as f:
    for r in real:
        f.write("PC%s\t[%s|%s|x%s]\t%s\n" % (r["pc_id"],r["category"],r["first_file"],r["occurrences"],r["pc_text"].replace("\n","\\n")))
with open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/_unused_ns.txt","w",encoding="utf-8") as f:
    for i,b in unused:
        f.write("NS%d\t%s/%s\tEN: %s\n\tZH: %s\n" % (i,b["section"],b["block"],b["en"].replace("\n","\\n"),b["zh"].replace("\n","\\n")))
print("real",len(real),"unused",len(unused))
