import sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
env = UnityPy.load(r"__PROJECT_ROOT__\00_勘察\_orig\level4.orig")
sf = list(env.files.values())[0]
for pid, offs in ((25148,[976,996,1020]), (25147,[30116])):
    raw = sf.objects[pid].get_raw_data()
    for off in offs:
        start = off-8
        print(pid, off, raw[start:off+40].hex(" "))
        ln = struct.unpack_from("<i", raw, off)[0]
        print("   len",ln,"bytes after str:", raw[off+4+ln:off+4+ln+8].hex(" "))
