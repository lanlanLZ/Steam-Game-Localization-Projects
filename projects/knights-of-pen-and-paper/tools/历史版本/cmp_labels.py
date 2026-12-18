import os,struct
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
def load(fn):
    env=UnityPy.load(os.path.join(G,fn))
    return [f for f in env.files.values() if os.path.basename(f.name)==fn][0]
l1=load("level1"); l2=load("level2")
print("level1 externals:",[e.path for e in l1.externals])
for pid in (557,):
    d=l1.objects[pid].get_raw_data()
    print("L1",pid,len(d)); print(d.hex(" "))
for pid in (3867,):
    d=l2.objects[pid].get_raw_data()
    print("L2",pid,len(d)); print(d.hex(" "))
