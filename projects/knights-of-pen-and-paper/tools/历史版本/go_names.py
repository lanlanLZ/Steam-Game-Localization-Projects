import os,sys
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
fn="resources.assets"
env=UnityPy.load(os.path.join(G,fn))
af=[f for f in env.files.values() if os.path.basename(f.name)==fn][0]
names=[]
for pid,o in af.objects.items():
    if o.type.name=="GameObject":
        try:
            t=o.read_typetree()
        except Exception as e:
            continue
        names.append((pid,t.get("m_Name","")))
names.sort(key=lambda x:x[1])
print(len(names),"gameobjects")
for pid,n in names:
    print(pid,repr(n))
