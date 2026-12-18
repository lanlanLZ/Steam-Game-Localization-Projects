import struct, UnityPy, io, sys
from collections import Counter
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
for f in ["level1","level2","resources.assets","sharedassets1.assets","sharedassets2.assets"]:
    p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"+"\\"+f
    env=UnityPy.load(p); sf=env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
    c=Counter(); big=[]
    for pid,o in sf.objects.items():
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        if len(raw)<20: continue
        fid,scr=struct.unpack_from('<iq',raw,16)
        c[scr]+=1
        if scr==221: big.append((pid,len(raw)))
    print(f, dict(c.most_common(8)), "effectlabel", big[:5])
