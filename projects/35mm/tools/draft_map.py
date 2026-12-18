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
real=[r for r in rows if r["status"]=="none" and not is_junk(r)]
out={}
for r in real:
    pn=norm(r["pc_text"]); pw=words(r["pc_text"])
    best=None
    for i,b in enumerate(blocks):
        nn=norm(b["en"]); nw=words(b["en"])
        if not pn or not nn: continue
        ratio=difflib.SequenceMatcher(None,pn,nn).ratio()
        cov=len(pw&nw)/max(1,len(pw))
        score=0.5*ratio+0.5*cov
        if best is None or score>best[0]:
            best=(score,ratio,cov,i,b)
    score,ratio,cov,i,b = best
    out[r["pc_id"]]={"pc":r["pc_text"],"category":r["category"],"file":r["first_file"],
                     "occ":r["occurrences"],"score":round(score,3),"ratio":round(ratio,3),
                     "cov":round(cov,3),"ns_index":i,"ns_section":b["section"],"ns_block":b["block"],
                     "ns_en":b["en"],"ns_zh":b["zh"]}
json.dump(out,open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/fill_map_draft.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for k,v in out.items():
    print("PC%s s=%.3f r=%.3f c=%.3f | %r" % (k,v["score"],v["ratio"],v["cov"],v["pc"][:60]))
    print("    NS%d %s/%s %r" % (v["ns_index"],v["ns_section"],v["ns_block"],v["ns_en"][:70]))
