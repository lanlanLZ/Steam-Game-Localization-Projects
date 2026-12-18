import csv
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
out=[]
for term in ("超载","耐力","威力","躲避"):
    out.append(f"### {term}")
    n=0
    for r in rows:
        if term in r["zh"]:
            out.append(f'EN: {r["en"][:70]}')
            out.append(f'ZH: {r["zh"][:70]}')
            n+=1
            if n>=6: break
    out.append("")
open(r"__WORKSPACE__\vermintide2_cn\review\term_contexts.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
