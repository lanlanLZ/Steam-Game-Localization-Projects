import json
runs=json.load(open(r"__WORKSPACE__\vermintide2_cn\runs.json",encoding="utf-8"))
for r in runs:
    if abs(r["start"]-0x13de45f)<0x2000:
        print("near:",hex(r["start"]),hex(r["end"]),r["count"],r["ascii"],r["cjk"])
# exact?
print("exact:", any(r["start"]==0x13de45f for r in runs))
