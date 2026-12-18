import struct, UnityPy
def rd(raw,mo,pp):
    f=mo+pp+16
    nl=struct.unpack_from('<i',raw,f+20)[0]
    co=(f+24+nl+3)&~3
    n=struct.unpack_from('<i',raw,co)[0]
    return [struct.unpack_from('<8i',raw,co+4+32*i) for i in range(n)]
old=open(r"__WORKSPACE__\old_uifont_raw.bin",'rb').read(); og=rd(old,24,8)
env=UnityPy.load(r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets")
ng=rd(env.file.objects[1192].get_raw_data(),32,12)
so=set(g[0] for g in og); sn=set(g[0] for g in ng)
print("new glyphs not in old:", sorted(sn-so)[:80])
print("count", len(sn-so), "old total", len(so), "new total", len(sn))
