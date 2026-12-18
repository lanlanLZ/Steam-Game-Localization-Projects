import csv
keys=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\keys_zh.csv",encoding="utf-8-sig")))
pairs=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
zh2en={}
for p in pairs: zh2en.setdefault(p["zh"],p["en"])
ok=0; norm=[k for k in keys if not k["key"].startswith("$KEY") and k["zh"]!="nil"]
for k in norm:
    if k["zh"] in zh2en: ok+=1
print("normal keys",len(norm),"joined to en",ok, f"{ok/len(norm):.1%}")
for pat in ("talent","trait","property","weapon","career","achv","display","menu"):
    print(pat, sum(1 for k in keys if pat in k["key"].lower()))
