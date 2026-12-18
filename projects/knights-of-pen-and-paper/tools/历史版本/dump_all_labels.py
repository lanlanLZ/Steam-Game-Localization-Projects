import os,struct,glob
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
def classmap():
    ggm=UnityPy.load(os.path.join(G,"globalgamemanagers.assets"))
    gaf=[f for f in ggm.files.values() if f.name.endswith(".assets")][0]
    m={}
    for pid,o in gaf.objects.items():
        if o.type.name=="MonoScript":
            d=o.get_raw_data(); n=struct.unpack_from("<i",d,0)[0]
            m[pid]=d[4:4+n].decode("utf8","replace")
    return m
ms=classmap()
files=["resources.assets","sharedassets0.assets","sharedassets1.assets","sharedassets2.assets","level0","level1","level2"]
for fn in files:
    p=os.path.join(G,fn)
    if not os.path.exists(p): continue
    env=UnityPy.load(p)
    af=[f for f in env.files.values() if os.path.basename(f.name)==fn][0]
    objs=af.objects
    def go_name(pp):
        fid,pid=pp
        o=objs.get(pid)
        if o is None or o.type.name!="GameObject": return "?"
        d=o.get_raw_data(); n=struct.unpack_from("<i",d,0)[0]
        return d[4:4+n].decode("utf8","replace")
    out=[]
    for pid,o in objs.items():
        if o.type.name!="MonoBehaviour": continue
        d=o.get_raw_data()
        if len(d)<32: continue
        fid,sp=struct.unpack_from("<iq",d,16)
        if ms.get(sp)!="UILabel": continue
        go=struct.unpack_from("<iq",d,0)
        off=32+12+16+4+4
        ff=struct.unpack_from("<iq",d,off); off+=12
        ln=struct.unpack_from("<i",d,off)[0]; off+=4
        txt=d[off:off+ln].decode("utf8","replace")
        out.append((go_name(go),ff,txt))
    print("==",fn,len(out),"labels")
    for n,ff,t in out[:40]:
        print("   %-28s font=%s text=%r"%(n[:28],ff,t[:40]))
