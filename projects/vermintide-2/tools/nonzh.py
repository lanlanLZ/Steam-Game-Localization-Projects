import re, csv
from collections import Counter, defaultdict
p=r"__USER_HOME__\AppData\Roaming\fatshark\Vermintide 2\console_logs\console-2026-10-24-05.24.04-852ec6bf-ad24-4aa6-9032-5bbaf4c844c5.log"
pat=re.compile(r"\[VCNKEY\]\t([^\t]+)\t(.*)$")
data=defaultdict(Counter)
with open(p,encoding="utf-8",errors="replace") as f:
    for line in f:
        m=pat.search(line)
        if m: data[m.group(1)][m.group(2).rstrip()]+=1
cjk=re.compile(r"[\u4e00-\u9fff]")
eng=[(k,c.most_common(1)[0][0]) for k,c in data.items() if not cjk.search(c.most_common(1)[0][0]) and len(c.most_common(1)[0][0])>2]
print("non-cjk texts",len(eng))
for k,t in eng[:15]: print(k,"|",t[:70])
open(r"__WORKSPACE__\vermintide2_cn\dump_nonzh.txt","w",encoding="utf-8").write("\n".join(f"{k}\t{t}" for k,t in eng))
