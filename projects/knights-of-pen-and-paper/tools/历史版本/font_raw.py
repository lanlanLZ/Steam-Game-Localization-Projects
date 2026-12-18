import UnityPy, re
for tag,p in [("OLD",r"__USER_HOME__\Downloads\patch\knightspp_Data\Resources\unity default resources"),
              ("NEW",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\Resources\unity default resources")]:
    env=UnityPy.load(p)
    for o in env.objects:
        if o.type.name=='Font':
            raw=o.get_raw_data()
            print(tag,"len",len(raw))
            print(raw[:300].hex())
            print([s.decode('latin1') for s in re.findall(rb'[\x20-\x7e]{3,}',raw)][:20])
