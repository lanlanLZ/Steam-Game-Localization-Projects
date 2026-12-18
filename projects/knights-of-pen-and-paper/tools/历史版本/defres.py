import UnityPy, os
for tag,p in [("OLD",r"__USER_HOME__\Downloads\patch\knightspp_Data\Resources\unity default resources"),
              ("NEW",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\Resources\unity default resources")]:
    print("="*20,tag,os.path.getsize(p))
    env=UnityPy.load(p)
    for o in env.objects:
        raw=o.get_raw_data()
        if o.type.name in ('Font','TextAsset','MonoBehaviour','Shader','Texture2D'):
            if o.type.name=='Texture2D':
                continue
            print("  ",o.type.name,o.path_id,len(raw))
