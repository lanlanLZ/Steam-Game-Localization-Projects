import UnityPy, os
for tag,p in [("OLD",r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"),
              ("NEW",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets")]:
    print("="*20,tag,os.path.getsize(p))
    env=UnityPy.load(p)
    by={}
    for o in env.objects:
        t=o.type.name
        by.setdefault(t,[]).append(o)
    for t,lst in by.items():
        tot=sum(len(o.get_raw_data()) for o in lst)
        print(f"  {t}: n={len(lst)} total_raw={tot}")
        if t=='MonoBehaviour':
            for o in sorted(lst,key=lambda x:-len(x.get_raw_data()))[:5]:
                print("    MB",o.path_id,len(o.get_raw_data()))
