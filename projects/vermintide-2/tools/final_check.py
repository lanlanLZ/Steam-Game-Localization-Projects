import csv
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
print("en_zh rows",len(rows),"cols",list(rows[0].keys()))
a=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\audit_report.csv",encoding="utf-8-sig")))
print("audit rows",len(a))
