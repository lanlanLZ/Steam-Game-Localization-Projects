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
env=UnityPy.load(os.path.join(G,"level2"))
af=[f for f in env.files.values() if os.path.basename(f.name)=="level2"][0]
objs=af.objects
go=objs[660].read_typetree()
print("GO name:",go.get("m_Name"))
for c in go.get("m_Component",[]):
    cp=c["component"]["m_PathID"]
    o=objs.get(cp)
    if not o: continue
    if o.type.name=="MonoBehaviour":
        d=o.get_raw_data()
        fid,sp=struct.unpack_from("<iq",d,16)
        print(" comp",cp,ms.get(sp,len(d)&0))
    else:
        print(" comp",cp,o.type.name)
for pid,o in objs.items():
    if o.type.name!="MonoBehaviour": continue
    d=o.get_raw_data()
    if len(d)<40: continue
    fid,sp=struct.unpack_from("<iq",d,16)
    if ms.get(sp)!="UILabel": continue
    g=struct.unpack_from("<iq",d,0)
    if g[1]!=660: continue
    print("LABEL pid",pid,"rawlen",len(d))
    print(d[:200].hex(" "))
