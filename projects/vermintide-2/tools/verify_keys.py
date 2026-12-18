import csv, struct
from collections import Counter
def m64(data, seed=0):
    m=0xc6a4a7935bd1e995; r=47
    h=(seed ^ (len(data)*m)) & 0xFFFFFFFFFFFFFFFF
    n=len(data)//8
    for i in range(n):
        k=struct.unpack_from("<Q",data,i*8)[0]
        k=(k*m)&0xFFFFFFFFFFFFFFFF; k^=k>>r; k=(k*m)&0xFFFFFFFFFFFFFFFF
        h^=k; h=(h*m)&0xFFFFFFFFFFFFFFFF
    tail=data[n*8:]
    for i,b in enumerate(tail): h^=b<<(8*i)
    if tail: h=(h*m)&0xFFFFFFFFFFFFFFFF
    h^=h>>r; h=(h*m)&0xFFFFFFFFFFFFFFFF; h^=h>>r
    return h
d=open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\keys_zh.csv",encoding="utf-8-sig")))
print("keys",len(rows))
found=0; miss=[]; weird=0
for r in rows:
    k=r["key"]
    if k.startswith("$KEY") or r["zh"]=="nil":
        weird+=1; continue
    h=m64(k.encode())>>32
    if d.find(struct.pack("<I",h))>=0: found+=1
    else: miss.append(k)
print("normal",len(rows)-weird,"hash found",found,"miss",len(miss),"weird",weird)
print("miss sample",miss[:10])
pref=Counter(k.split("_")[0] for k in [r["key"] for r in rows] if not r["key"].startswith("$KEY"))
print("top prefixes",pref.most_common(12))
