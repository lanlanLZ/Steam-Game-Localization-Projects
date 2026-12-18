import os,struct,glob
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
ggm=UnityPy.load(os.path.join(G,"globalgamemanagers.assets"))
gaf=[f for f in ggm.files.values() if f.name.endswith(".assets")][0]
ms={}
for pid,o in gaf.objects.items():
    if o.type.name=="MonoScript":
        d=o.get_raw_data(); n=struct.unpack_from("<i",d,0)[0]
        ms[pid]=d[4:4+n].decode("utf8","replace")
def readstr(d,off):
    n=struct.unpack_from("<i",d,off)[0]
    return d[off+4:off+4+n].decode("utf8","replace"), off+4+n
for fn in ["resources.assets","sharedassets1.assets","sharedassets2.assets","level2"]:
    p=os.path.join(G,fn)
    if not os.path.exists(p): continue
    env=UnityPy.load(p)
    af=[f for f in env.files.values() if os.path.basename(f.name)==fn][0]
    objs=af.objects
    goname={}
    for pid,o in objs.items():
        if o.type.name=="GameObject":
            try: goname[pid]=o.read_typetree().get("m_Name","")
            except Exception: pass
    rows=[]
    for pid,o in objs.items():
        if o.type.name!="MonoBehaviour": continue
        d=o.get_raw_data()
        if len(d)<32: continue
        fid,sp=struct.unpack_from("<iq",d,16)
        nm=ms.get(sp)
        if nm!="LabelLocalization": continue
        off=32; k,off=readstr(d,off); s,off=readstr(d,off)
        go=struct.unpack_from("<iq",d,0)
        rows.append((k,s,goname.get(go[1],"?"),pid))
    print("==",fn,len(rows))
    for k,s,g,pid in rows:
        print("  %-32s sheet=%-9s go=%r pid=%d"%(k,s,g,pid))
