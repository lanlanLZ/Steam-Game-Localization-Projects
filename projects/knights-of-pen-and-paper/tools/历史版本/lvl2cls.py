import os, struct, collections, UnityPy
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
env=UnityPy.load(os.path.join(base,'level2'))
sf=env.file
c=collections.Counter()
for obj in sf.objects.values():
    raw=obj.get_raw_data()
    if len(raw)<24: continue
    fid,pid=struct.unpack_from('<iq',raw,16)
    c[(fid,pid)]+=1
for k,v in c.most_common(20): print(k,v)
