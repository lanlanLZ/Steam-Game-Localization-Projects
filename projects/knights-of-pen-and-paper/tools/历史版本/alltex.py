import UnityPy
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.type.name!='Texture2D': continue
    try:
        d=o.read(); print(o.path_id,d.m_Name,d.m_Width,d.m_Height,d.m_TextureFormat,len(d.image_data) if d.image_data else 0)
    except Exception as e:
        print(o.path_id,"ERR",e, len(o.get_raw_data()))
