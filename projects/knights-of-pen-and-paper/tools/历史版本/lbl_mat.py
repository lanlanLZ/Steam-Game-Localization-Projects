import struct, UnityPy
def scan(path):
    env=UnityPy.load(path)
    sf=env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
    out={}
    for pid,o in sf.objects.items():
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        if len(raw)<60: continue
        fid,script=struct.unpack_from('<iq',raw,16)
        if script!=401: continue
        mat=struct.unpack_from('<iq',raw,32)
        out[pid]=(mat,len(raw))
    return out
for f in ["level1","level2","resources.assets","sharedassets1.assets","sharedassets2.assets"]:
    try:
        d=scan(r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"+"\\"+f)
    except Exception as e:
        print(f,"err",e); continue
    from collections import Counter
    c=Counter(v[0] for v in d.values())
    print(f, len(d), c.most_common(6))
