import csv
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
targets=["Raiment of the True King (Unverified)","Protect thyself from the fell winds","Wanderers in the Wild Collection","Clad your favorite hero","Grab yourself a new set of armour"]
for t in targets:
    hit=[r for r in rows if r["en"].startswith(t)]
    for h in hit: print(h["block"], h["idx"], "|", h["en"][:60], "||", h["zh"][:40])
