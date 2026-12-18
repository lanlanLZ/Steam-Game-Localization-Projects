import struct
d=open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
def walk(blob):
    p=blob-8; ent=[]
    while p>=0:
        h,off=struct.unpack_from("<II",d,p)
        if off>0x200000: break
        ent.append((h,off)); 
        if off==0: break
        p-=8
    ent.reverse(); return ent, p
en,ens=walk(0x1e98); zh,zhs=walk(0x5353c)
print("en n",len(en),"start",hex(ens),"zh n",len(zh),"start",hex(zhs))
he=set(h for h,o in en); hz=set(h for h,o in zh)
print("hash overlap",len(he&hz),"en unique",len(he),"zh unique",len(hz))
print("monotonic en", all(en[i][0]<en[i+1][0] for i in range(len(en)-1)))
print("monotonic zh", all(zh[i][0]<zh[i+1][0] for i in range(len(zh)-1)))
# sample strings at offsets
for i in (0,1,2,10,100):
    h,o=en[i]; e0=0x1e98+o; e1=d.find(b"\x00",e0)
    print("en",i,hex(h),hex(o),repr(d[e0:e1][:60]))
