import struct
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
pairs=[("properties_block_cost","格挡消耗减免"),("career_active_name_wh_2","上膛待发"),("victor_priest_6_3_desc",None)]
for key,zh in pairs:
    h=m64(key.encode())>>32
    pos=d.find(struct.pack("<I",h))
    off=struct.unpack_from("<I",d,pos+4)[0] if pos>=0 else None
    print(key,"hash",hex(h),"entry",hex(pos) if pos>=0 else None,"off",hex(off) if off is not None else None)
    if zh:
        sp=d.find(zh.encode())
        print("   zh at",hex(sp) if sp>=0 else None,"base=zh-off",hex(sp-off) if sp>=0 and off is not None else None)
