import csv
rows = list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\audit_report.csv", encoding="utf-8-sig")))
out=[]
for cat in ("placeholder_order","placeholder_count","number_mismatch"):
    sel=[r for r in rows if r["category"]==cat]
    out.append(f"=== {cat} ({len(sel)}) ===")
    for r in sel:
        out.append("EN: "+r["en"]); out.append("ZH: "+r["zh"]); out.append("D : "+r["detail"]); out.append("")
open(r"__WORKSPACE__\vermintide2_cn\preview_high.txt","w",encoding="utf-8").write("\n".join(out))
print(len(rows))
