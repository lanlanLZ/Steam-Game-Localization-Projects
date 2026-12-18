import csv
from collections import defaultdict
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
b=defaultdict(list)
for r in rows: b[r["block"]].append(r)
for blk in ("0x129a2a","0x130411","0x13783a","0x318b6a"):
    rs=sorted(b[blk], key=lambda r:int(r["idx"]))
    out=[f"### {blk} n={len(rs)}"]
    for r in rs[:16]:
        out.append(f'{r["idx"]:>3} EN: {r["en"][:70]}')
        out.append(f'    ZH: {r["zh"][:70]}')
    open(rf"__WORKSPACE__\vermintide2_cn\review\blk_{blk}.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
