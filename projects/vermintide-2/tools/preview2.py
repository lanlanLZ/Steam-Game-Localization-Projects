import csv
rows = list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\audit_report.csv", encoding="utf-8-sig")))
out=[]
for cat in ("same_en_diff_zh","untranslated","mixed_english"):
    sel=[r for r in rows if r["category"]==cat]
    out.append(f"=== {cat} ({len(sel)}) ===")
    for r in sel[:18]:
        out.append("EN: "+r["en"][:180]); out.append("ZH: "+r["zh"][:180]); out.append("D : "+r["detail"][:220]); out.append("")
open(r"__WORKSPACE__\vermintide2_cn\preview_medium.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
