import csv
keys=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\keys_zh.csv",encoding="utf-8-sig")))
for p in ("markus_","bardin_","kerillian_","victor_","sienna_","career_active","career_passive","talent"):
    print(p, sum(1 for k in keys if k["key"].startswith(p) or p in k["key"]))
samp=[k["key"] for k in keys if k["key"].startswith("sienna_")][:8]
print("sienna sample", samp)
