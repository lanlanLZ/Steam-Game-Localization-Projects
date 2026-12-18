d=open(r"__WORKSPACE__\vermintide2_cn\boot.bin","rb").read()
i=-1
for _ in range(4):
    i=d.find(b"Localize",i+1)
    if i<0: break
    print(hex(i), d[max(0,i-120):i+160])
    print("---")
print("lua paths:", d.count(b"scripts/"))
j=d.find(b"scripts/")
print(hex(j) if j>=0 else None, d[j:j+120] if j>=0 else b"")
