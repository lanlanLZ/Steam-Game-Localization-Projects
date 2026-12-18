import UnityPy, os
base_old=r"__USER_HOME__\Downloads\patch\knightspp_Data"
base_new=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
for tag,b,names in [("OLD",base_old,["level0","level1","level2","mainData"]),
                    ("NEW",base_new,["level0","level1","level2","globalgamemanagers"])]:
    for n in names:
        p=os.path.join(b,n)
        if not os.path.exists(p): continue
        env=UnityPy.load(p)
        mb=[(len(o.get_raw_data()),o.path_id) for o in env.objects if o.type.name=='MonoBehaviour']
        mb.sort(reverse=True)
        print(tag,n,os.path.getsize(p),"MBs",len(mb),"top",mb[:5])
