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
tr={}; go2tr={}
for pid,o in sf.objects.items():
    if o.type.name in ("Transform","RectTransform"):
        t=o.read_typetree()
        tr[pid]=(t["m_GameObject"]["m_PathID"], [c["m_PathID"] for c in t["m_Children"]])
        go2tr[t["m_GameObject"]["m_PathID"]]=pid
texts={}
for pid,o in sf.objects.items():
    if o.type.name!="MonoBehaviour": continue
    raw=o.get_raw_data()
    fid,spid=struct.unpack("<iq",raw[16:28])
    if st.get(spid)!="Text": continue
    gf,gp=struct.unpack("<iq",raw[0:12])
    ln=struct.unpack_from("<i",raw,252)[0]
    texts[gp]=raw[256:256+ln].decode("utf-8","replace")
def walk(g,d,out):
    out.append("  "*d+f"{go.get(g)}"+(f"  TEXT={texts[g]!r}" if g in texts else ""))
    t=go2tr.get(g)
    if t:
        for c in tr[t][1]: walk(tr[c][0],d+1,out)
for name in ("Icon_Balloon","Icon_Can","InventoryPanel","InventoryMenu","Items_OB_text_ENG"):
    for g,n in go.items():
        if n==name:
            out=[]; walk(g,0,out); print("\n".join(out[:25])); print("---")
            break
