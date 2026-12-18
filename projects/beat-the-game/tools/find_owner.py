import sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
env = UnityPy.load(r"__PROJECT_ROOT__\00_勘察\_orig\level4.orig")
sf = list(env.files.values())[0]
targets = ["Resume game", "Settings", "Exit Game", "Language", "Balloon", "Help", "Credits"]
hits = {}
for pid, o in sf.objects.items():
    if o.type.name != "MonoBehaviour":
        continue
    raw = o.get_raw_data()
    for t in targets:
        b = t.encode()
        c = raw.count(b)
        if c:
            hits.setdefault(t, []).append((pid, len(raw), c))
for t, v in hits.items():
    print(t, len(v), v[:12])
