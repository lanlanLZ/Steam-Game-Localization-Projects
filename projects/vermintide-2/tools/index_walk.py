import struct
d=open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
blob=0x1e98
p=blob-8
entries=[]
while p>=0:
    h,off=struct.unpack_from("<II",d,p)
    if off>0x200000: break
    entries.append((p,h,off))
    if off==0: break
    p-=8
entries.reverse()
print("count",len(entries),"start",hex(entries[0][0]),"end",hex(entries[-1][0]+8))
print("first5",[(hex(p),hex(h),hex(o)) for p,h,o in entries[:5]])
print("last5",[(hex(p),hex(h),hex(o)) for p,h,o in entries[-5:]])
# validate: offsets strictly increasing, all < len
offs=[o for _,_,o in entries]
print("monotonic", all(offs[i]<offs[i+1] for i in range(len(offs)-1)), "max",hex(max(offs)))
# try reading strings at offsets
ok=0
for p,h,o in entries[:20]:
    e0=blob+o; e1=d.find(b"\x00",e0)
    s=d[e0:e1]
    try: s.decode("utf-8"); ok+=1
    except: pass
print("first20 decode ok",ok)
for p,h,o in entries[:5]:
    e0=blob+o; e1=d.find(b"\x00",e0)
    print(hex(o), d[e0:e1][:60])
