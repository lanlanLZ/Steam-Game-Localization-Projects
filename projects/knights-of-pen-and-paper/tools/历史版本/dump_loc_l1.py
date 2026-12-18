import os,struct
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
ggm=UnityPy.load(os.path.join(G,"globalgamemanagers.assets"))
gaf=[f for f in ggm.files.values() if f.name.endswith(".assets")][0]
ms={}
for pid,o in gaf.objects.items():
    if o.type.name=="MonoScript":
        d=o.get_raw_data(); n=struct.unpack_from("<i",d,0)[0]
        ms[pid]=d[4:4+n].decode("utf8","replace")
env=UnityPy.load(os.path.join(G,"level1"))
af=[f for f in env.files.values() if os.path.basename(f.name)=="level1"][0]
objs=af.objects
goname={}
for pid,o in objs.items():
    if o.type.name=="GameObject":
        try: goname[pid]=o.read_typetree().get("m_Name","")
        except Exception: pass
def comps(go_pid):
    o=objs.get(go_pid)
    if not o or o.type.name!="GameObject": return []
    t=o.read_typetree()
    return t.get("m_Component",[])
def readstr(d,off):
    n=struct.unpack_from("<i",d,off)[0]
    return d[off+4:off+4+n].decode("utf8","replace"), off+4+n
cnt=0
for pid,o in objs.items():
    if o.type.name!="MonoBehaviour": continue
    d=o.get_raw_data()
    if len(d)<32: continue
    fid,sp=struct.unpack_from("<iq",d,16)
    if ms.get(sp)!="LabelLocalization": continue
    off=32
    k,off=readstr(d,off)
    s,off=readstr(d,off)
    go=struct.unpack_from("<iq",d,0)
    # find label component text on same GO
    txt=""
    for c in comps(go[1]):
        cp=c["component"]["m_PathID"] if isinstance(c,dict) else c["m_PathID"]
        oo=objs.get(cp)
        if oo and oo.type.name=="MonoBehaviour":
            dd=oo.get_raw_data()
            if len(dd)>60:
                f2,s2=struct.unpack_from("<iq",dd,16)
                if ms.get(s2)=="UILabel":
                    q=32+12+16+4+4+12
                    ln=struct.unpack_from("<i",dd,q)[0]
                    txt=dd[q+4:q+4+ln].decode("utf8","replace")
    print("key=%-34s sheet=%-10s go=%r text=%r"%(k,s,goname.get(go[1],"?"),txt))
    cnt+=1
print("total",cnt)
