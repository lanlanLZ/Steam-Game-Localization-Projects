import UnityPy
for tag,p in [("OLD-res",r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"),
              ("NEW-res",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"),
              ("OLD-def",r"__USER_HOME__\Downloads\patch\knightspp_Data\Resources\unity default resources"),
              ("NEW-def",r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\Resources\unity default resources")]:
    print("="*25,tag)
    env=UnityPy.load(p)
    for o in env.objects:
        if o.type.name=='Texture2D':
            try:
                d=o.read()
                print(f"  {d.m_Name[:40]:40} {d.m_Width}x{d.m_Height} fmt={d.m_TextureFormat} size={d.m_CompleteImageSize}")
            except Exception as e:
                print("  ERR",o.path_id,str(e)[:60])
