import csv, re
from collections import defaultdict, Counter
pairs=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
groups=defaultdict(Counter)
for p in pairs:
    en=p["en"].strip(); zh=p["zh"].strip()
    if 0<len(en)<=30 and zh: groups[en][zh]+=1
GENERIC={"All","Yes","No","Help!","Wait!","Come here!","Over there!","Mine!","Come on!","Get clear!","Get here!","Almost there.","Survive!","No!","Yes.","Help me!","I need that!","Wait!","Go!","Run!","Fire!","Left","Right","Forward","Back"}
rows=[]
for en,c in groups.items():
    if len(c)<2: continue
    if not re.match(r"^[A-Z][A-Za-z' \-]+$", en): continue
    if en in GENERIC: continue
    canon,cnt=c.most_common(1)[0]
    for zh,n in c.most_common()[1:]:
        rows.append((en,canon,cnt,zh,n))
rows.sort(key=lambda r:(-(r[2]+r[4]), r[0]))
with open(r"__WORKSPACE__\vermintide2_cn\review\term_unify_candidates.csv","w",encoding="utf-8-sig",newline="") as fh:
    w=csv.writer(fh); w.writerow(["en","canonical_zh","canon_count","variant_zh","variant_count"]); w.writerows(rows)
print("candidates",len(rows),"terms",len(set(r[0] for r in rows)))
for r in rows[:12]: print(r)
