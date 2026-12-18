import sys, struct, json
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
ROOT = r"__PROJECT_ROOT__"
env = UnityPy.load(ROOT + r"\00_勘察\_orig\level4.orig")
sf = list(env.files.values())[0]
scripts = UnityPy.load(r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data\globalgamemanagers.assets")
st = {}
for o in scripts.objects:
    if o.type.name == "MonoScript":
        st[o.path_id] = o.read().m_ClassName if hasattr(o.read(), "m_ClassName") else ""
def go_name(pid):
    raw = sf.objects[pid].get_raw_data()
    ln = struct.unpack_from("<i", raw, 28)[0]
    return raw[32:32+ln].decode("utf-8", "replace")
def strings(raw):
    out, i = [], 0
    while i < len(raw) - 4:
        ln = struct.unpack_from("<i", raw, i)[0]
        if 1 <= ln <= 300 and i+4+ln <= len(raw):
            try:
                s = raw[i+4:i+4+ln].decode("utf-8")
                if all(32 <= ord(c) < 127 or c in "\n\r\t" or ord(c) > 0x7f for c in s):
                    out.append((i, s)); i += 4+ln; continue
            except UnicodeDecodeError:
                pass
        i += 1
    return out
for pid, o in sf.objects.items():
    if o.type.name != "MonoBehaviour":
        continue
    raw = o.get_raw_data()
    fid, spid = struct.unpack("<iq", raw[16:28])
    if st.get(spid) != "TextMeshProUGUI":
        continue
    ss = strings(raw)
    # m_text 一般是最后一条较长串
    cand = [x for x in ss if len(x[1]) > 0]
    print("=" * 60)
    print("pid", pid, "go:", go_name(struct.unpack("<iq", raw[0:12])[1] if True else 0), "size", len(raw))
    for off, s in ss[-6:]:
        print("   ", off, repr(s[:100]))
