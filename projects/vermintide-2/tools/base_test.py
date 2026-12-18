import struct
d=open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
def idx(blob):
    p=blob-8; ent=[]
    while p>=0:
        h,off=struct.unpack_from("<II",d,p)
        if off>0x1000000: break
        ent.append((h,off))
        if off==0: break
        p-=8
    ent.reverse(); return ent,p+8
for blob in (0x1e98,0x5353c):
    ent,start=idx(blob)
    print("blob",hex(blob),"n",len(ent),"index_start",hex(start))
    for base in (blob, start, 0):
        ok=0
        for h,off in ent:
            p=base+off
            if 0<p<len(d) and d[p-1]==0 and 32<=d[p]<127: ok+=1
        print("  base",hex(base),"ok",ok,"/",len(ent))
    # sample fields
    print("  first fields",[hex(o) for _,o in ent[:6]])
