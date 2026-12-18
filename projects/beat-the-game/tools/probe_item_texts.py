# -*- coding: utf-8 -*-
import sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
ROOT=r"__PROJECT_ROOT__"
env=UnityPy.load(ROOT+r"\00_勘察\_orig\level4.orig")
sf=list(env.files.values())[0]
ext=[o.path for o in sf.externals]
st={}
for o in UnityPy.load(r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data\globalgamemanagers.assets").objects:
    if o.type.name=="MonoScript": st[o.path_id]=getattr(o.read(),"m_ClassName","")
go={}
font={}
for pid,o in sf.objects.items():
    if o.type.name=="GameObject":
        try: go[pid]=o.read_typetree().get("m_Name","")
        except Exception: pass
def read_str(raw,off):
    ln=struct.unpack_from("<i",raw,off)[0]; return raw[off+4:off+4+ln].decode("utf-8","replace")
rows=[]
for pid,o in sf.objects.items():
    if o.type.name!="MonoBehaviour": continue
    raw=o.get_raw_data()
    fid,spid=struct.unpack("<iq",raw[16:28])
    if st.get(spid)!="Text": continue
    gf,gp=struct.unpack("<iq",raw[0:12])
    ff,fp=struct.unpack("<iq",raw[196:208])
    txt=read_str(raw,252)
    rows.append((go.get(gp,f"GO{gp}"),(ff,fp),txt.strip()[:40]))
for r in sorted(rows):
    print(r[0],"|",r[1],"|",repr(r[2]))
