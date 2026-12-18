# -*- coding: utf-8 -*-
import os, sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
env = UnityPy.load(os.path.join(DATA, "level4"))
print("files:", list(env.files.keys()))
for name, f in env.files.items():
    ext = getattr(f, "externals", None)
    print("--", os.path.basename(name), "externals:", ext)
mbs = [o for o in env.objects if o.type.name == "MonoBehaviour"]
print("MonoBehaviour count", len(mbs))
for o in mbs[:5]:
    raw = o.get_raw_data()
    print(o.path_id, len(raw), raw[:32].hex())
