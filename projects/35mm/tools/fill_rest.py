import json, re, difflib

MAP = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/pc_to_ns_map.tsv"
BLK = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/ns_blocks.json"

rows = []
with open(MAP, encoding="utf-8") as f:
    hdr = f.readline().rstrip("\n").split("\t")
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 11:
            rows.append(dict(zip(hdr, p)))
blocks = json.load(open(BLK, encoding="utf-8"))

JUNK_HINT = re.compile(r"^(Particles|Mobile|UI|Legacy|Shader|Standard|Skybox|Sprites|Nature|FX|Water|Toon|Unlit|Hidden|Diffuse|VertexLit)\b")
CREDIT_HINT = re.compile(r"(Prokofiev|musopen|Sergei|Noskov|Sonata|No\.\s*\d|www\.|http|\.com|\.org|Copyright|\(c\)|®|™)", re.I)
def is_junk(r):
    t = r["pc_text"].strip()
    if r["category"] == "label" and " " not in t and len(t) <= 6: return True
    if JUNK_HINT.match(t): return True
    if "/" in t and " " not in t: return True
    if CREDIT_HINT.search(t): return True
    if t in ("", "-"): return True
    return False

def norm(s):
    s = s.replace("\\r"," ").replace("\\n"," ").replace("\\r\\n"," ")
    s = s.replace("’","'").replace("‘","'").replace("“",'"').replace("”",'"')
    s = s.replace("—","-").replace("–","-").replace("…","...")
    s = re.sub(r"\s+"," ",s).strip().lower()
    return s
def words(s):
    return set(w for w in re.findall(r"[a-z0-9']+", norm(s)) if len(w) >= 4)

used = set()
for r in rows:
    if r["status"] != "none" and r["ns_section"]:
        used.add((r["ns_section"], r["ns_block"]))
unused = [(i,b) for i,b in enumerate(blocks) if (b["section"], str(b["block"])) not in used]

unmapped = [r for r in rows if r["status"] == "none"]
real = [r for r in unmapped if not is_junk(r)]
junk = [r for r in unmapped if is_junk(r)]
print("unmapped", len(unmapped), "real", len(real), "junk", len(junk))

pairs = []
for r in real:
    pn = norm(r["pc_text"]); pw = words(r["pc_text"])
    for i,b in unused:
        nn = norm(b["en"]); nw = words(b["en"])
        if not pn or not nn: continue
        ratio = difflib.SequenceMatcher(None, pn, nn).ratio()
        cov = len(pw & nw) / max(1,len(pw))
        score = 0.5*ratio + 0.5*cov
        pairs.append((score, ratio, cov, r["pc_id"], i, b, r))
pairs.sort(key=lambda x: -x[0])

assigned_pc = {}; assigned_ns = {}
for score, ratio, cov, pid, i, b, r in pairs:
    if pid in assigned_pc or i in assigned_ns: continue
    if score < 0.40: continue
    assigned_pc[pid] = (score, ratio, cov, i, b)
    assigned_ns[i] = pid

out = []
for r in real:
    a = assigned_pc.get(r["pc_id"])
    out.append((r, a))

with open(r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/fill_rest_candidates.tsv","w",encoding="utf-8") as f:
    f.write("pc_id\tcategory\tfile\tocc\tpc_text\tscore\tratio\tcov\tns#\tns_section\tns_block\tns_en\tns_zh\n")
    for r, a in out:
        if a:
            score, ratio, cov, i, b = a
            f.write("\t".join([r["pc_id"], r["category"], r["first_file"], r["occurrences"], r["pc_text"],
                               "%.3f"%score, "%.3f"%ratio, "%.3f"%cov, str(i), b["section"], str(b["block"]),
                               b["en"].replace("\t"," "), b["zh"].replace("\t"," ")]) + "\n")
        else:
            f.write("\t".join([r["pc_id"], r["category"], r["first_file"], r["occurrences"], r["pc_text"],
                               "","","","","","","",""]) + "\n")

print("assigned", len(assigned_pc), "of", len(real))
print("="*100)
for r, a in out:
    print("[%s] %s (%s x%s) %r" % (r["pc_id"], r["category"], r["first_file"], r["occurrences"], r["pc_text"][:95]))
    if a:
        score, ratio, cov, i, b = a
        print("   -> score=%.3f ratio=%.3f cov=%.3f NS#%d %s/%s" % (score, ratio, cov, i, b["section"], b["block"]))
        print("      EN: %r" % b["en"][:110])
        print("      ZH: %r" % b["zh"][:110])
