import csv, re
from collections import defaultdict, Counter
pairs=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
g=defaultdict(Counter)
for p in pairs:
    en=p["en"].strip(); zh=p["zh"].strip()
    if 0<len(en)<=34 and zh and len(zh)<=18: g[en][zh]+=1
rows=[]
for en,c in g.items():
    if len(c)<2: continue
    canon,n=c.most_common(1)[0]
    for zh,k in c.most_common()[1:]:
        rows.append((en,canon,n,zh,k,len(c)))
rows.sort(key=lambda r:(-(r[2]+r[4]), r[0]))
with open(r"__WORKSPACE__\vermintide2_cn\review\term_all_groups.csv","w",encoding="utf-8-sig",newline="") as fh:
    w=csv.writer(fh); w.writerow(["en","canonical","canon_n","variant","variant_n","n_variants"]); w.writerows(rows)
print(len(rows),"variant rows,",len(set(r[0] for r in rows)),"terms")
