import UnityPy,struct
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id in (1192,1193,1190,70):
        raw=o.get_raw_data(); print("====",o.path_id,o.type.name,len(raw))
        print(raw[:80].hex(' '))
