import struct, os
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
b=r"__STEAM_DIR__\steamapps\common\Warhammer Vermintide 2\bundle"
cands=["resource_packages/scripts","resource_packages/gameplay","resource_packages/boot","scripts","gameplay",
       "resource_packages/strings","resource_packages/menu","resource_packages/localization","localization"]
for c in cands:
    h="%016x"%m64(c.encode())
    p=os.path.join(b,h)
    print(f"{c:38s} {h} {'FOUND' if os.path.exists(p) else '-'}")
