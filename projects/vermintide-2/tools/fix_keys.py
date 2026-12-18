import csv, re
from collections import defaultdict
pairs=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
keys=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\keys_zh.csv",encoding="utf-8-sig")))
def norm(s): return re.sub(r"\s+","",s)
zh2key={}
for k in keys:
    zh2key.setdefault(norm(k["zh"]), k["key"])
fixes=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\review\placeholder_order_fixes.csv",encoding="utf-8-sig")))
hit=0
out=[]
for f in fixes:
    k=zh2key.get(norm(f["zh_current"]))
    out.append((f["id"],k or "",f["zh_current"][:40],f["zh_fixed"][:40]))
    hit+= 1 if k else 0
print("fixes",len(fixes),"key found",hit)
for r in out: print(r[0], r[1])
open(r"__WORKSPACE__\vermintide2_cn\review\fix_keys_probe.txt","w",encoding="utf-8").write("\n".join(f"{a}\t{b}\t{c}\t{d}" for a,b,c,d in out))
