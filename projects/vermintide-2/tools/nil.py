import re
from collections import Counter, defaultdict
p=r"__USER_HOME__\AppData\Roaming\fatshark\Vermintide 2\console_logs\console-2026-10-24-05.54.11-856bd18e-49cc-4f5c-8412-edbbb7a1c8be.log"
pat=re.compile(r"\[VCNKEY\]\t([^\t]+)\t(.*)$")
data=defaultdict(Counter)
for line in open(p,encoding="utf-8",errors="replace"):
    m=pat.search(line)
    if m: data[m.group(1)][m.group(2).rstrip()]+=1
nil=[k for k,c in data.items() if c.most_common(1)[0][0]=="nil"]
print("total keys",len(data),"nil",len(nil))
hero=[k for k in nil if k.startswith(("sienna_","markus_","bardin_","kerillian_","victor_","career_"))]
print("hero nil",len(hero))
open(r"__WORKSPACE__\vermintide2_cn\nil_keys.txt","w",encoding="utf-8").write("\n".join(nil[:200]))
open(r"__WORKSPACE__\vermintide2_cn\hero_nil.txt","w",encoding="utf-8").write("\n".join(hero[:100]))
