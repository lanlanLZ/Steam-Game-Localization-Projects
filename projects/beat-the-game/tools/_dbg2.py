# -*- coding: utf-8 -*-
import os, sys, struct, collections
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
env = UnityPy.load(os.path.join(DATA, "level4"))
go  = set(o.path_id for o in env.objects if o.type.name in ("GameObject","Transform","RectTransform"))
print("n go/tr", len(go))
ms_env = UnityPy.load(os.path.join(DATA, "globalgamemanagers.assets"))
scripts = {}
for o in ms_env.objects:
    if o.type.name == "MonoScript":
        scripts[o.path_id] = o
print("n monoscript", len(scripts))
print("sample script pids", list(scripts)[:10])
# look at a GameObject raw to learn layout
for o in env.objects:
    if o.type.name == "Transform":
        print("Transform", o.path_id, o.get_raw_data()[:24].hex()); break
ok=collections.Counter()
for o in env.objects:
    if o.type.name != "MonoBehaviour": continue
    raw=o.get_raw_data()
    w=struct.unpack("<8i", raw[:32])
    # candidates: (word0,word1) as go
    if w[0]==0 and w[1] in go: ok["go@0-1"]+=1
    if w[0]==0 and w[2] in go: ok["go@0+2"]+=1
    if w[3]==1 and w[4] in scripts: ok["scr@3-4"]+=1
    if w[4]==1 and w[5] in scripts: ok["scr@4-5"]+=1
    if (w[4],w[5]) in [(1,0x67)]: ok["x"]+=1
    if w[2]==1 and w[3] in scripts: ok["scr@2-3"]+=1
    if w[0]==0 and w[1] in scripts: ok["scr@0-1"]+=1
print(ok)
