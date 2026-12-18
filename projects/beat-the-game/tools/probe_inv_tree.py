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
tr={}
for pid,o in sf.objects.items():
    if o.type.name in ("Transform","RectTransform"):
        t=o.read_typetree()
        tr[pid]=(t["m_GameObject"]["m_PathID"], [c["m_PathID"] for c in t["m_Children"]])
# map GO -> transform
go2tr={}
for tpid,(g,ch) in tr.items(): go2tr[g]=tpid
def walk(tpid,d,out):
    g,ch=tr[tpid]
    txt=""
    for cpid,co in sf.objects.items():
        pass
    out.append("  "*d+f"{go.get(g,'?')}")
    for c in ch: walk(c,d+1,out)
# text per GO
texts={}
for pid,o in sf.objects.items():
    if o.type.name!="MonoBehaviour": continue
    raw=o.get_raw_data()
    fid,spid=struct.unpack("<iq",raw[16:28])
    if st.get(spid)!="Text": continue
    gf,gp=struct.unpack("<iq",raw[0:12])
    ln=struct.unpack_from("<i",raw,252)[0]
    texts[gp]=raw[256:256+ln].decode("utf-8","replace")
hits=[(g,go.get(g)) for g in go if any(k in (go.get(g) or "") for k in ("Inventory","Item","Icon_"))]
print("GO hits:", len(hits))
for g,n in sorted(hits,key=lambda x:x[1] or "")[:40]:
    print(" ", g, n, "| text:", repr(texts.get(g,""))[:40])
