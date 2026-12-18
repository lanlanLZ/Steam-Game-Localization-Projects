# -*- coding: utf-8 -*-
import os, sys, struct, collections
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
env = UnityPy.load(os.path.join(DATA, "level4"))
ms_env = UnityPy.load(os.path.join(DATA, "globalgamemanagers.assets"))
scripts = {}
for o in ms_env.objects:
    if o.type.name == "MonoScript":
        d = o.read()
        scripts[o.path_id] = (getattr(d,'m_ClassName','') or '', getattr(d,'m_Name','') or '')
print("script 103:", scripts.get(103), " script 4:", scripts.get(4))
dist = [collections.Counter() for _ in range(8)]
cnt = collections.Counter()
for o in env.objects:
    if o.type.name != "MonoBehaviour": continue
    w = struct.unpack("<8i", o.get_raw_data()[:32])
    for i in range(8): dist[i][w[i]] += 1
for i in range(8):
    print(i, dist[i].most_common(4), "distinct", len(dist[i]))
