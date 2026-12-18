import re
from collections import Counter, defaultdict
p=r"__USER_HOME__\AppData\Roaming\fatshark\Vermintide 2\console_logs\console-2026-10-24-05.54.11-856bd18e-49cc-4f5c-8412-edbbb7a1c8be.log"
pat=re.compile(r"\[VCNKEY\]\t([^\t]+)\t(.*)$")
data=defaultdict(Counter); n=0
for line in open(p,encoding="utf-8",errors="replace"):
    m=pat.search(line)
    if m:
        n+=1; data[m.group(1)][m.group(2).rstrip()]+=1
print("lines",n,"keys",len(data))
cjk=re.compile(r"[\u4e00-\u9fff]")
eng=[(k,c.most_common(1)[0][0]) for k,c in data.items() if c.most_common(1)[0][0]!="nil" and not cjk.search(c.most_common(1)[0][0])]
print("english texts",len(eng))
for k,t in eng[:15]: print(k,"|",t[:80])
tal=[(k,c.most_common(1)[0][0]) for k,c in data.items() if k.startswith(("sienna_","markus_","bardin_","kerillian_","victor_"))]
print("hero keys",len(tal))
for k,t in tal[:8]: print(k,"|",t[:60])
