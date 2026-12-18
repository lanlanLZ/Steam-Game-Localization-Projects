import os,struct
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
for fn in ["sharedassets1.assets","sharedassets2.assets"]:
    env=UnityPy.load(os.path.join(G,fn))
    af=[f for f in env.files.values() if os.path.basename(f.name)==fn][0]
    for pid in (1192,1193,2,4,1190,2266):
        o=af.objects.get(pid)
        print(fn,pid,o.type.name if o else None, len(o.get_raw_data()) if o else None)
