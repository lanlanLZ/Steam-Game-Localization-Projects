import sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
ROOT = r"__PROJECT_ROOT__"
env = UnityPy.load(ROOT + r"\00_勘察\_orig\level4.orig")
sf = list(env.files.values())[0]
files = {i: f for i, f in enumerate(env.files.values())}
scripts = {}
for o in UnityPy.load(r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data\globalgamemanagers.assets").objects:
    if o.type.name == "MonoScript":
        d = o.read(); scripts[o.path_id] = getattr(d, "m_ClassName", "")
def s_at(raw, off):
    ln = struct.unpack_from("<i", raw, off)[0]
    return raw[off+4:off+4+ln].decode("utf-8","replace")
def go_of(raw):
    fid, pid = struct.unpack("<iq", raw[0:12])
    if fid == 0: return s_at(sf.objects[pid].get_raw_data(), 28) if pid in sf.objects else "?"
    return "?"
fonts = {}
env2 = UnityPy.load(ROOT + r"\00_勘察\_orig\sharedassets0.assets.orig")
for o in list(env2.files.values())[0].objects.values():
    if o.type.name == "Font": fonts[("s0", o.path_id)] = o.read_typetree().get("m_Name")
for o in sf.objects.values():
    if o.type.name == "Font": fonts[("l4", o.path_id)] = o.read_typetree().get("m_Name")
rows = []
for pid, o in sf.objects.items():
    if o.type.name != "MonoBehaviour": continue
    raw = o.get_raw_data()
    fid, spid = struct.unpack("<iq", raw[16:28])
    if scripts.get(spid) != "Text": continue
    gname = go_of(raw)
    ffid, fpid = struct.unpack("<iq", raw[160:172])
    fname = fonts.get((("s0" if ffid else "l4"), fpid), f"f{ffid}:{fpid}")
    txt = s_at(raw, 252)
    rows.append((gname, fname, txt))
for r in rows:
    if any(k in r[0].lower() for k in ["balloon","soda","item","icon","inventory","casette","cassette","crystal","stick","can"]):
        print(r)
print("---- fonts used ----")
from collections import Counter
for f, c in Counter(r[1] for r in rows).most_common():
    print(f, c)
