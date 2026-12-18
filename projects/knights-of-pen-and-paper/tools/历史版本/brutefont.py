import UnityPy,struct
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets2.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.type.name=='MonoBehaviour' and o.path_id==89: raw=o.get_raw_data()
print("len",len(raw))
print("ints 70..110:",[(i,struct.unpack_from('<i',raw,i)[0]) for i in range(70,112,4)])
tail=32
def tryparse(start,kerning):
    off=start
    try:
        cnt=struct.unpack_from('<i',raw,off)[0]; off+=4
        if not (0<cnt<2000): return None
        ok=True
        for i in range(cnt):
            v=struct.unpack_from('<8i',raw,off); off+=32
            if not (0<=v[0]<0x3000): return None
            if not (0<=v[1]<512 and 0<=v[2]<512 and 0<v[3]<=512 and 0<v[4]<=512): return None
            if kerning:
                kn=struct.unpack_from('<i',raw,off)[0]; off+=4
                if not (0<=kn<100): return None
                off+=8*kn
        if off+32!=len(raw): return None
        return (cnt,off)
    except struct.error:
        return None
for kerning in (True,False):
    for s in range(80,130,4):
        r=tryparse(s,kerning)
        if r: print("FOUND start",s,"kerning",kerning,r)
