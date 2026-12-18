import struct, UnityPy
def rd(raw,mo,pp):
    uv=struct.unpack_from('<4f',raw,mo+pp)
    f=mo+pp+16
    cnt=struct.unpack_from('<i',raw,f)[0]; size,base,w,h=struct.unpack_from('<4i',raw,f+4)
    nl=struct.unpack_from('<i',raw,f+20)[0]; name=raw[f+24:f+24+nl].decode()
    co=(f+24+nl+3)&~3
    n=struct.unpack_from('<i',raw,co)[0]; g0=co+4
    gs=[struct.unpack_from('<8i',raw,g0+32*i) for i in range(n)]
    return dict(uv=uv,cnt=cnt,size=size,base=base,w=w,h=h,name=name,n=n,gs=gs)
old=open(r"__WORKSPACE__\old_uifont_raw.bin",'rb').read(); o=rd(old,24,8)
env=UnityPy.load(r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets")
nraw=env.file.objects[1192].get_raw_data(); n=rd(nraw,32,12)
for tag,x in (("OLD",o),("NEW",n)):
    print(tag, {k:v for k,v in x.items() if k!='gs'})
od={g[0]:g for g in o['gs']}; nd={g[0]:g for g in n['gs']}
for ch in "Aag1.*的 ":
    print(repr(ch), "OLD",od.get(ord(ch)), "NEW",nd.get(ord(ch)))
print("old heights",sorted(set(g[4] for g in o['gs']))[:12])
print("new heights",sorted(set(g[4] for g in n['gs']))[:12])
print("new adv",sorted(set(g[7] for g in n['gs']))[:14],"old adv",sorted(set(g[7] for g in o['gs']))[:14])
