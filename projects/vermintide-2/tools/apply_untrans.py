import csv, sys
sys.path.insert(0, r"__WORKSPACE__\vermintide2_cn\tools")
from untrans_fixes import T
rows=[r for r in csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\audit_report.csv",encoding="utf-8-sig")) if r["category"]=="untranslated"]
out=[]
for i,r in enumerate(rows,1):
    zh=T.get(i)
    if zh: out.append((r["en"],zh))
with open(r"__WORKSPACE__\vermintide2_cn\review\untranslated_fixes.csv","w",encoding="utf-8-sig",newline="") as fh:
    w=csv.writer(fh); w.writerow(["en","zh"]); w.writerows(out)
print("rows",len(rows),"translated",len(out),"skipped",len(rows)-len(out))
