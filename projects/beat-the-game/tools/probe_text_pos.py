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
# GO -> RectTransform
rt={}
for pid,o in sf.objects.items():
    if o.type.name in ("RectTransform",):
        t=o.read_typetree(); rt[t["m_GameObject"]["m_PathID"]]=(t.get("m_AnchoredPosition"),t.get("m_SizeDelta"),t.get("m_AnchorMin"))
for pid,o in sf.objects.items():
    if o.type.name!="MonoBehaviour": continue
    raw=o.get_raw_data()
    fid,spid=struct.unpack("<iq",raw[16:28]); cls=st.get(spid)
    if cls not in ("Text","TextMeshProUGUI"): continue
    gf,gp=struct.unpack("<iq",raw[0:12])
    off=252 if cls=="Text" else 196
    ln=struct.unpack_from("<i",raw,off)[0]
    txt=raw[off+4:off+4+ln].decode("utf-8","replace").strip()[:28]
    ap=rt.get(gp)
    if ap and ap[0]:
        y=ap[0].get("y",0)
        print(f"{y:9.1f} {cls[:5]} {go.get(gp,'?')[:28]:28s} {txt!r}")
