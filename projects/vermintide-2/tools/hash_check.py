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
keys=["properties_block_cost","career_active_name_bw_4","markus_mercenary_passive_power_level_on_proc_desc","victor_priest_6_3_desc","damage_taken"]
d=open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
for k in keys:
    h=m64(k.encode())
    lo=h & 0xFFFFFFFF
    i=d.find(struct.pack("<I",lo))
    print(k, hex(h), "lo32",hex(lo), "found at", hex(i) if i>=0 else None)
