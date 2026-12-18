import UnityPy, collections
def names(p):
    env=UnityPy.load(p)
    out=collections.Counter()
    details=[]
    for o in env.objects:
        if o.type.name=='MonoBehaviour':
            try:
                ms=o.read().m_Script
                if ms is None: continue
                m=ms.read()
                key=(m.m_ClassName, m.m_AssemblyName)
                out[key]+=1
                details.append((key,len(o.get_raw_data()),o.path_id))
            except Exception as e:
                out[('?',str(e)[:40])]+=1
    return out,details
for tag,p in [("OLD-res",r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"),
              ("OLD-sh1",r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"),
              ("NEW-res",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"),
              ("NEW-sh1",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets1.assets")]:
    c,d=names(p)
    print("="*15,tag)
    for k,v in c.most_common(15): print("  ",k,v)
    print("  biggest:",sorted(d,key=lambda x:-x[1])[:4])
