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
careers="markus_mercenary markus_huntsman markus_knight markus_questing_knight bardin_ranger bardin_ironbreaker bardin_slayer bardin_engineer kerillian_waywatcher kerillian_maidenguard kerillian_shade kerillian_thorn_sister victor_witchhunter victor_bountyhunter victor_zealot victor_priest sienna_adept sienna_scholar sienna_unchained sienna_necromancer".split()
hits=[]; total=0
for c in careers:
    for r in range(1,7):
        for col in range(1,4):
            for suffix in ("","_desc"):
                k=f"{c}_{r}_{col}{suffix}"; total+=1
                h=m64(k.encode())>>32
                if d.find(struct.pack("<I",h))>=0: hits.append(k)
print("candidates",total,"hits",len(hits))
print(hits[:10])
open(r"__WORKSPACE__\vermintide2_cn\talent_keys_generated.txt","w",encoding="utf-8").write("\n".join(hits))
