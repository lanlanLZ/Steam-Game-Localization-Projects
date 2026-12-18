import json, re, difflib
MAP=r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/pc_to_ns_map.tsv"
BLK=r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/ns_blocks.json"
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
def norm(s):
    s=s.replace("\\r"," ").replace("\\n"," ")
    s=s.replace("’","'").replace("‘","'").replace("“",'"').replace("”",'"').replace("—","-").replace("–","-").replace("…","...")
    return re.sub(r"\s+"," ",s).strip().lower()
def words(s): return set(w for w in re.findall(r"[a-z0-9']+",norm(s)) if len(w)>=4)
used={}
for r in rows:
    if r["status"]!="none" and r["ns_section"]:
        used[(r["ns_section"],r["ns_block"])]=(r["pc_id"],float(r["ratio"] or 0))
real=[r for r in rows if r["status"]=="none" and not is_junk(r)]
print("unmapped real:",len(real))
for r in real:
    pn=norm(r["pc_text"]); pw=words(r["pc_text"])
    best=[]
    for i,b in enumerate(blocks):
        nn=norm(b["en"]); nw=words(b["en"])
        if not pn or not nn: continue
        ratio=difflib.SequenceMatcher(None,pn,nn).ratio()
        cov=len(pw&nw)/max(1,len(pw))
        score=0.5*ratio+0.5*cov
        u=used.get((b["section"],str(b["block"])))
        best.append((score,ratio,cov,i,b["section"],b["block"],b["en"],b["zh"],u))
    best.sort(key=lambda x:-x[0])
    top=[x for x in best[:2] if x[0]>=0.45]
    print("\n[PC%s] %s %r"%(r["pc_id"],r["category"],r["pc_text"][:80]))
    for x in best[:3]:
        usedinfo="USED by PC%s ratio %.2f"%(x[8][0],x[8][1]) if x[8] else "free"
        print("   score=%.3f ratio=%.3f cov=%.3f NS%d %s/%s [%s]"%(x[0],x[1],x[2],x[3],x[4],x[5],usedinfo))
        print("      NSen=%r"%x[6][:80])
