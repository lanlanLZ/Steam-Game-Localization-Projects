import UnityPy, os
for tag,p in [("OLD-sh1",r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"),
              ("OLD-sh2",r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets2.assets"),
              ("NEW-sh1",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets1.assets"),
              ("NEW-sh2",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets2.assets")]:
    print("="*20,tag,os.path.getsize(p))
    env=UnityPy.load(p)
    mb=[o for o in env.objects if o.type.name=='MonoBehaviour']
    sizes=sorted(((len(o.get_raw_data()),o.path_id) for o in mb),reverse=True)
    print("  MB count",len(mb),"top:",sizes[:8])
