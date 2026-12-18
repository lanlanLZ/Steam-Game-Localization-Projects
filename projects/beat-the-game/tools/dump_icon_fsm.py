import struct, re, sys
P=r"__PROJECT_ROOT__\00_勘察\_orig\level4.orig"
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs\pylib")
import UnityPy
env=UnityPy.load(P)
sf=list(env.files.values())[0]
objs=sf.objects

def goname(oid):
    try:
        o=objs[oid]
        t=o.read_typetree()
        return t.get("m_Name","")
    except Exception as e:
        return None

res=[]
for oid,o in objs.items():
    if o.type.name!="MonoBehaviour": continue
    raw=o.get_raw_data()
    if len(raw)<32: continue
    fid,pid=struct.unpack("<iq", raw[0:12])
    if fid!=0: continue
    nm=goname(pid)
    if not nm or not nm.startswith("Icon_"): continue
    strs=[m.group().decode('utf-8','replace') for m in re.finditer(rb"[\x20-\x7e]{3,40}", raw)]
    res.append((oid,nm,len(raw),strs))
for oid,nm,sz,strs in sorted(res,key=lambda x:x[1]):
    print(f"== [{nm}] pid={oid} size={sz}")
    print("   ", " | ".join(strs[:20]))
