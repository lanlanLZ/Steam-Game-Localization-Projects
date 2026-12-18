import UnityPy,os,glob
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
for f in ["resources.assets","sharedassets1.assets","sharedassets2.assets"]:
    env=UnityPy.load(os.path.join(base,f))
    print("==",f)
    for o in env.objects:
        if o.type.name!='Texture2D': continue
        t=o.read()
        sd=getattr(t,'m_StreamData',None)
        print("  ",o.path_id,t.m_Name,f"{t.m_Width}x{t.m_Height}","fmt",t.m_TextureFormat,
              "stream",(sd.path,sd.offset,sd.size) if sd else None, "datasize",len(t.image_data) if hasattr(t,'image_data') else '?')
