import re, csv
from collections import Counter, defaultdict
p=r"__USER_HOME__\AppData\Roaming\fatshark\Vermintide 2\console_logs\console-2026-10-24-05.24.04-852ec6bf-ad24-4aa6-9032-5bbaf4c844c5.log"
pat=re.compile(r"\[VCNKEY\]\t([^\t]+)\t(.*)$")
data=defaultdict(Counter)
with open(p,encoding="utf-8",errors="replace") as f:
    for line in f:
        m=pat.search(line)
        if m: data[m.group(1)][m.group(2).rstrip()]+=1
print("keys in log",len(data))
old={r["key"]:r["zh"] for r in csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\keys_zh.csv",encoding="utf-8-sig"))}
new=[k for k in data if k not in old]
print("new keys",len(new))
changed=[k for k in data if k in old and data[k].most_common(1)[0][0]!=old[k]]
print("changed texts",len(changed))
for k in changed[:10]:
    print("CHG",k,"| old:",old[k][:60],"| new:",data[k].most_common(1)[0][0][:60])
for k in new[:10]:
    print("NEW",k,"|",data[k].most_common(1)[0][0][:60])
