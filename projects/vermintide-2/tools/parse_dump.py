import re, csv
from collections import Counter, defaultdict
p=r"__USER_HOME__\AppData\Roaming\fatshark\Vermintide 2\console_logs\console-2026-10-24-05.24.04-852ec6bf-ad24-4aa6-9032-5bbaf4c844c5.log"
pat=re.compile(r"\[VCNKEY\]\t([^\t]+)\t(.*)$")
data=defaultdict(Counter); total=0
with open(p,encoding="utf-8",errors="replace") as f:
    for line in f:
        m=pat.search(line)
        if not m: continue
        total+=1
        data[m.group(1)][m.group(2).rstrip("\n")]+=1
print("lines",total,"keys",len(data))
multi=sum(1 for k,v in data.items() if len(v)>1)
print("keys with >1 text",multi)
rows=[]
for k,c in data.items():
    text,cnt=c.most_common(1)[0]
    rows.append((k,text,len(c),sum(c.values())))
rows.sort()
with open(r"__WORKSPACE__\vermintide2_cn\keys_zh.csv","w",encoding="utf-8-sig",newline="") as fh:
    w=csv.writer(fh); w.writerow(["key","zh","variants","hits"]); w.writerows(rows)
print("saved",len(rows))
for r in rows[:8]: print(r)
