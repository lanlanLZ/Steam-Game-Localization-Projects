# -*- coding: utf-8 -*-
import sys, struct, collections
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
cnt=collections.Counter(); tm=[]
for pid,o in sf.objects.items():
    if o.type.name!="MonoBehaviour": continue
    raw=o.get_raw_data()
    fid,spid=struct.unpack("<iq",raw[16:28]); cls=st.get(spid) or f"?{spid}"
    cnt[cls]+=1
    if cls=="TextMesh":
        gf,gp=struct.unpack("<iq",raw[0:12]); tm.append((pid,go.get(gp),len(raw)))
print(cnt.most_common(20))
print("TextMesh:",tm[:10])
