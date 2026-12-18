import csv
rows = list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\audit_report.csv", encoding="utf-8-sig")))
sel=[r for r in rows if r["category"]=="number_mismatch"]
out=[]
for i,r in enumerate(sel,1):
    out.append(f"[{i}] {r['detail']}")
    out.append("EN: "+r["en"])
    out.append("ZH: "+r["zh"])
    out.append("")
open(r"__WORKSPACE__\vermintide2_cn\review\num28.txt","w",encoding="utf-8").write("\n".join(out))
print(len(sel))
