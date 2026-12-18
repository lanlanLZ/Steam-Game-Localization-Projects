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
targets={"209fb8c3c0a8c3a4","4e6a9317aab221e1","e7852992f40eb619","f947413beea2c331"}
cands=["resource_packages/VCNFix/VCNFix","core","resource_packages/core","core/boot","resource_packages/boot",
       "core/wwise_bank_reference","resource_packages/wwise_bank_reference","core/global_resources",
       "resource_packages/global_resources","core/stingray_renderer/renderer","foundation/resource_packages/boot"]
for c in cands:
    h="%016x"%m64(c.encode())
    print(c, h, "MATCH" if h in targets else "")
