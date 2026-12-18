import UnityPy, struct, os, collections
D = r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
files = ["resources.assets","sharedassets0.assets","sharedassets1.assets","sharedassets2.assets","level0","level1","level2"]
res = collections.Counter()
per = collections.defaultdict(collections.Counter)
for f in files:
    p = os.path.join(D,f)
    if not os.path.exists(p): continue
    env = UnityPy.load(p); sf = env.file
    ext = [os.path.basename(str(e.path)) if e.path else '?' for e in sf.externals]
    for pid,obj in sf.objects.items():
        if obj.type.name!='MonoBehaviour': continue
        raw = obj.get_raw_data()
        if len(raw)<60: continue
        fid,spid = struct.unpack_from('<iq',raw,16)
        if spid!=401: continue
        off=32+12+16+4+4
        ff,fp = struct.unpack_from('<iq',raw,off)
        if ff==0: tgt=f
        elif 1<=ff<=len(ext): tgt=ext[ff-1]
        else: tgt='?%d'%ff
        per[f][(tgt,fp)]+=1
        res[(tgt,fp)]+=1
print("distinct font refs:")
for k,v in res.most_common(30): print("  ",k,v)
print("per file:")
for f,c in per.items(): print(" ",f,dict(c))
