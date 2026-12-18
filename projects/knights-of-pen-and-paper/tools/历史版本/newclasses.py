import UnityPy,struct,os
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
# script map from globalgamemanagers.assets
tbl={}
env=UnityPy.load(os.path.join(base,'globalgamemanagers.assets'))
for o in env.objects:
    if o.type.name!='MonoScript': continue
    try:
        d=o.read(); tbl[o.path_id]=d.m_ClassName
    except Exception as e: tbl[o.path_id]=('ERR',)
print("scripts",len(tbl), "UIFont",[k for k,v in tbl.items() if v=='UIFont'], "UIAtlas",[k for k,v in tbl.items() if v=='UIAtlas'])
for f in ['resources.assets','sharedassets1.assets','sharedassets2.assets','level0','level1','level2']:
    p=os.path.join(base,f)
    if not os.path.exists(p): continue
    env=UnityPy.load(p)
    seen={}
    for o in env.objects:
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        # new: go 12 bytes, enabled 1 + pad3, script pptr 12
        fid,pid=struct.unpack_from('<iq',raw,16)
        seen.setdefault(tbl.get(pid,('?',pid)),[]).append(o.path_id)
    print("==",f,len(env.objects))
    for k,v in sorted(seen.items(), key=lambda kv:-len(kv[1]))[:12]:
        print("  ",k,len(v),v[:4])
