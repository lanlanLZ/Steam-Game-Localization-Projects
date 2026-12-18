import struct, UnityPy
def rd(raw,mo):
    # mo = offset of mMat
    uv=struct.unpack_from('<4f',raw,mo+12)
    f=mo+28
    cnt=struct.unpack_from('<i',raw,f)[0]; size,base,w,h=struct.unpack_from('<4i',raw,f+4)
    nl=struct.unpack_from('<i',raw,f+20)[0]; name=raw[f+24:f+24+nl].decode()
    co=f+24+nl
    co=(co+3)&~3
    n=struct.unpack_from('<i',raw,co)[0]; g0=co+4
    gs=[struct.unpack_from('<8i',raw,g0+32*i) for i in range(n)]
    return dict(uv=uv,cnt=cnt,size=size,base=base,w=w,h=h,name=name,n=n,g0=g0,gs=gs)
old=open(r"__WORKSPACE__\old_uifont_raw.bin",'rb').read()
print("OLD", {k:v for k,v in rd(old,24).items() if k!='gs'})
o=rd(old,24)
env=UnityPy.load(r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets")
nraw=env.file.objects[1192].get_raw_data()
print("NEW", {k:v for k,v in rd(nraw,32).items() if k!='gs'})
n=rd(nraw,32)
def d(g): return {x[0]:x for x in g}
od,nd=d(o['gs']),d(n['gs'])
for ch in "Aag1.*的":
    print(ch, "OLD",od.get(ord(ch)), "NEW",nd.get(ord(ch)))
print("old n",o['n'],"new n",n['n'])
print("old heights",sorted(set(x[4] for x in o['gs']))[:12],"new heights",sorted(set(x[4] for x in n['gs']))[:12])
print("new advances",sorted(set(x[7] for x in n['gs']))[:14],"old adv",sorted(set(x[7] for x in o['gs']))[:14])
