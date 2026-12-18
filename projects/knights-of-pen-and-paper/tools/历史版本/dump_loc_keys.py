import UnityPy, struct, os, collections
D = r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
files = ["resources.assets","sharedassets0.assets","sharedassets1.assets","sharedassets2.assets","level1","level2"]
def rstr(raw, off):
    n = struct.unpack_from('<i', raw, off)[0]
    s = raw[off+4:off+4+n].decode('utf-8','replace')
    o = off+4+n
    return s, (o+3)&~3
out=[]
for f in files:
    p=os.path.join(D,f)
    if not os.path.exists(p): continue
    env=UnityPy.load(p); sf=env.file
    for pid,obj in sf.objects.items():
        if obj.type.name!='MonoBehaviour': continue
        raw=obj.get_raw_data()
        if len(raw)<40: continue
        fid,spid=struct.unpack_from('<iq',raw,16)
        if spid!=378: continue
        try:
            key,o = rstr(raw,32)
            sheet,o2 = rstr(raw,o)
        except Exception: continue
        out.append((f,pid,key,sheet))
print("total labelLoc", len(out))
cnt=collections.Counter(sheet for _,_,_,sheet in out)
print("sheets:", cnt)
for row in out[:40]: print(row)
keys=[k for _,_,k,_ in out]
print("sample keys:", keys[:20])
