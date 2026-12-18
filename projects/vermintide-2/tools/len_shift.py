import csv
from collections import defaultdict
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
b=defaultdict(list)
for r in rows: b[r["block"]].append(r)
for blk in ("0x129a2a","0x130411","0x13783a","0x318b6a"):
    rs=sorted(b[blk],key=lambda r:int(r["idx"]))
    en=[len(r["en"]) for r in rs]; zh=[len(r["zh"]) for r in rs]
    print(blk,len(rs))
    print("  en",en[:14])
    print("  zh",zh[:14])
    # correlation over shifts
    best=(None,-9)
    for s in range(-8,9):
        pairs=[(en[i],zh[i+s]) for i in range(len(en)) if 0<=i+s<len(zh)]
        if len(pairs)<len(en)*0.7: continue
        import statistics
        xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
        try: c=statistics.correlation(xs,ys)
        except: c=0
        if c>best[1]: best=(s,c)
    print("  best shift",best)
