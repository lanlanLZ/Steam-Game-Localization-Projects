import csv, re
NUM=re.compile(r"\d+(?:[.,]\d+)?")
rows=[r for r in csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")) if r["block"]=="0x7cf23"]
out=[]
for r in rows:
    a=NUM.findall(r["en"]); b=NUM.findall(r["zh"])
    if a or b:
        out.append(f'EN: {r["en"][:90]}')
        out.append(f'ZH: {r["zh"][:90]}')
        out.append("")
open(r"__WORKSPACE__\vermintide2_cn\review\blk_0x7cf23.txt","w",encoding="utf-8").write("\n".join(out[:60]))
print(len(out)//3)
