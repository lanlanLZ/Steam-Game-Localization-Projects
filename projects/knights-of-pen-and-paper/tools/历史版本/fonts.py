import UnityPy, collections, os
paths=[
 ("OLD-default", r"__USER_HOME__\Downloads\patch\knightspp_Data\Resources\unity default resources"),
 ("NEW-default", r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\Resources\unity default resources"),
 ("OLD-res", r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"),
 ("NEW-res", r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"),
]
for tag,p in paths:
    print("="*30, tag, os.path.getsize(p))
    try:
        head=open(p,'rb').read(32); print(" head:", head[:24].hex(), head[:16])
        env=UnityPy.load(p)
        c=collections.Counter(o.type.name for o in env.objects)
        print(" types:", dict(c))
        for o in env.objects:
            if o.type.name in ('Font','TextAsset') :
                try:
                    d=o.read()
                    nm=getattr(d,'m_Name','?')
                    if o.type.name=='Font':
                        print("  FONT:", nm, "size", len(o.get_raw_data()))
                    elif nm.startswith(('ZH','CN')) or 'Lang' in nm:
                        print("  TA:", nm)
                except Exception as e:
                    print("  ERR", o.path_id, e)
    except Exception as e:
        print(" LOAD FAIL", e)
