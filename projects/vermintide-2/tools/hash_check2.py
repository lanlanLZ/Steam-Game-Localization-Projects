import struct, zlib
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
def m3_32(data, seed=0):
    c1=0xcc9e2d51; c2=0x1b873593; h=seed; n=len(data)//4
    for i in range(n):
        k=struct.unpack_from("<I",data,i*4)[0]
        k=(k*c1)&0xFFFFFFFF; k=((k<<15)|(k>>17))&0xFFFFFFFF; k=(k*c2)&0xFFFFFFFF
        h^=k; h=((h<<13)|(h>>19))&0xFFFFFFFF; h=(h*5+0xe6546b64)&0xFFFFFFFF
    tail=data[n*4:]; k=0
    for i,b in enumerate(tail): k|=b<<(8*i)
    if tail:
        k=(k*c1)&0xFFFFFFFF; k=((k<<15)|(k>>17))&0xFFFFFFFF; k=(k*c2)&0xFFFFFFFF; h^=k
    h^=len(data); h^=h>>16; h=(h*0x85ebca6b)&0xFFFFFFFF; h^=h>>13; h=(h*0xc2b2ae35)&0xFFFFFFFF; h^=h>>16
    return h
d=open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
keys=["properties_block_cost","career_active_name_bw_4","career_active_name_wh_2","victor_priest_6_3_desc"]
for k in keys:
    b=k.encode()
    cands={"m64lo":m64(b)&0xFFFFFFFF,"m64hi":m64(b)>>32,"m3":m3_32(b),"crc":zlib.crc32(b)}
    for name,v in cands.items():
        i=d.find(struct.pack("<I",v))
        if i>=0: print("HIT",k,name,hex(v),hex(i))
print("done")
