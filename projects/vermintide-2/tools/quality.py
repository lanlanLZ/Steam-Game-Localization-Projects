import csv, re
from collections import defaultdict
NUM=re.compile(r"\d+(?:[.,]\d+)?")
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
st=defaultdict(lambda:[0,0])
for r in rows:
    a,b=NUM.findall(r["en"].replace(",","")),NUM.findall(r["zh"].replace(",",""))
    if a or b:
        st[r["block"]][1]+=1
        if sorted(a)==sorted(b): st[r["block"]][0]+=1
out=[]
for k,(ok,n) in st.items():
    if n>=5: out.append((ok/n, ok, n, k))
out.sort()
for rate,ok,n,k in out[:15]:
    print(f"{k} {ok}/{n} = {rate:.2f}")
print("total blocks with digits:", len(out))
