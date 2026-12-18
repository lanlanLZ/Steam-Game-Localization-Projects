import csv
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\review\placeholder_order_fixes.csv",encoding="utf-8-sig")))
print("rows",len(rows),"cols",list(rows[0].keys()))
for r in rows[:3]:
    print(r["id"],"|",r["zh_fixed"])
