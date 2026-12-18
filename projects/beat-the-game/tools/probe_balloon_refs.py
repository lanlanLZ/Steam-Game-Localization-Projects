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
    out=[];i=0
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
for pid,o in sf.objects.items():
    if o.type.name!="MonoBehaviour": continue
    raw=o.get_raw_data()
    if b"Balloon" not in raw: continue
    fid,spid=struct.unpack("<iq",raw[16:28]); cls=st.get(spid)
    gf,gp=struct.unpack("<iq",raw[0:12])
    ss=strings(raw)
    hit=[x for x in ss if x[1] in ("Balloon","SodaCan")]
    print(f"pid={pid} cls={cls} go={go.get(gp)} size={len(raw)} hits={hit}")
    if cls=="PlayMakerUGuiComponentProxy":
        for off,s in ss: print("    ",off,repr(s[:60]))
