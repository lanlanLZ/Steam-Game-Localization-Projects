import csv
g = list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\glossary_candidates.csv", encoding="utf-8-sig")))
print("glossary rows", len(g))
out=[]
for r in g[:40]:
    out.append(f'{r["term_en"]} | {r["term_zh"]} | count={r["count"]} variants={r["variants_for_term"]}')
open(r"__WORKSPACE__\vermintide2_cn\preview_glossary.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
