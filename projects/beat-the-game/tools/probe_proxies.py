# -*- coding: utf-8 -*-
import sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
ROOT=r"__PROJECT_ROOT__"
env=UnityPy.load(ROOT+r"\00_勘察\_orig\level4.orig")
sf=list(env.files.values())[0]
st={}
for o in UnityPy.load(r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data\globalgamemanagers.assets").objects:
    if o.type.name=="MonoScript": st[o.path_id]=getattr(o.read(),"m_ClassName","")
go={}
for pid,o in sf.objects.items():
    if o.type.name=="GameObject":
        try: go[pid]=o.read_typetree().get("m_Name","")
        except Exception: pass
def strings(raw):
    out=[];i=28
    while i<len(raw)-4:
        ln=struct.unpack_from("<i",raw,i)[0]
        if 2<=ln<=200 and i+4+ln<=len(raw):
            try:
                s=raw[i+4:i+4+ln].decode("utf-8")
                if all(32<=ord(c)<127 or c in "\n\t" or ord(c)>0x7f for c in s) and any(ch.isalpha() for ch in s):
                    out.append((i,s)); i+=4+ln+((-ln)%4); continue
            except UnicodeDecodeError: pass
        i+=1
    return out
n=0
for pid,o in sf.objects.items():
    if o.type.name!="MonoBehaviour": continue
    raw=o.get_raw_data()
    fid,spid=struct.unpack("<iq",raw[16:28])
    if st.get(spid)!="PlayMakerUGuiComponentProxy": continue
    gf,gp=struct.unpack("<iq",raw[0:12])
    ss=strings(raw)
    n+=1
    if n<=30:
        print(f"[{pid}] go={go.get(gp)}", [(off,s[:40]) for off,s in ss][:8])
print("total proxies", n)
