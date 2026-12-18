import os,sys,struct
os.environ["PYTHONPATH"]="__WORKSPACE__/pylibs"
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
env=UnityPy.load(os.path.join(G,"level1"))
af=[f for f in env.files.values() if f.name.endswith("level1")][0]
objs=af.objects
# class map from ggm
ggm=UnityPy.load(os.path.join(G,"globalgamemanagers.assets"))
gaf=[f for f in ggm.files.values() if f.name.endswith(".assets")][0]
ms={}
for pid,o in gaf.objects.items():
    if o.type.name=="MonoScript":
        d=o.get_raw_data()
        n=struct.unpack_from("<i",d,0)[0]; name=d[4:4+n].decode("utf8","replace")
        ms[pid]=name
def script(pid):
    o=objs[pid]; d=o.get_raw_data()
    if len(d)<20: return "?",None
    fid,p=struct.unpack_from("<iq",d,16)
    return ms.get(p,str(p)),(fid,p)
labels=[]
for pid,o in objs.items():
    if o.type.name!="MonoBehaviour": continue
    nm,(fid,p)=script(pid)
    if nm!="UILabel": continue
    d=o.get_raw_data()
    off=32+12+16+4+4
    ff=struct.unpack_from("<iq",d,off); off+=12
    ln=struct.unpack_from("<i",d,off)[0]; off+=4
    txt=d[off:off+ln].decode("utf8","replace"); off+=ln
    off+=4  # maxlinewidth
    enc=struct.unpack_from("<b",d,off)[0]; off+=1
    mul=struct.unpack_from("<b",d,off)[0]; off+=1
    off+=1; off+=1
    eff=struct.unpack_from("<i",d,off)[0]
    # gameobject
    go=struct.unpack_from("<iq",d,0)
    labels.append((pid,txt,ff,enc,mul,eff,go))
print("labels:",len(labels))
for L in labels:
    print("pid=%d font=%s enc=%d mul=%d eff=%d txt=%r"%(L[0],L[2],L[3],L[4],L[5],L[1][:40]))
