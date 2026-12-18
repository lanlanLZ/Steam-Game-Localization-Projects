import UnityPy, os, sys
out=open("tex_shared.txt","w",encoding="utf-8")
files=[
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets0.assets","OLD sh0"),
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets","OLD sh1"),
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets2.assets","OLD sh2"),
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets3.assets","OLD sh3"),
 (r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets0.assets","NEW sh0"),
 (r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets1.assets","NEW sh1"),
 (r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets2.assets","NEW sh2"),
 (r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets3.assets","NEW sh3"),
]
for p,tag in files:
    if not os.path.exists(p):
        out.write(f"== {tag} missing {p}\n"); continue
    out.write(f"== {tag} size={os.path.getsize(p)}\n")
    try:
        env=UnityPy.load(p)
        cnt={}
        for o in env.objects:
            cnt[o.type.name]=cnt.get(o.type.name,0)+1
        out.write("  types: "+str(cnt)+"\n")
        for o in env.objects:
            if o.type.name in ('Texture2D','Font'):
                try:
                    d=o.read()
                    if o.type.name=='Font':
                        out.write(f"  FONT {getattr(d,'m_Name','?')} raw={len(o.get_raw_data())}\n")
                    else:
                        out.write(f"  TEX {d.m_Name} {d.m_Width}x{d.m_Height} fmt={d.m_TextureFormat} size={d.m_CompleteImageSize}\n")
                except Exception as e:
                    out.write(f"  ERR {o.path_id} {str(e)[:60]}\n")
    except Exception as e:
        out.write(f"  LOAD FAIL {e}\n")
out.close()
print("done")
