import UnityPy,struct,os,collections
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
tbl={}
env=UnityPy.load(os.path.join(base,'globalgamemanagers.assets'))
for o in env.objects:
    if o.type.name=='MonoScript':
        try: tbl[o.path_id]=o.read().m_ClassName
        except: pass
for f in ['level1','level2','resources.assets','sharedassets2.assets']:
    env=UnityPy.load(os.path.join(base,f))
    tally=collections.Counter()
    for o in env.objects:
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        pid=struct.unpack_from('<q',raw,16)[0]
        if tbl.get(pid)!='UILabel': continue
        # header: name len
        nl=struct.unpack_from('<i',raw,28)[0]; off=32+nl; off=(off+3)//4*4
        fid,fpid=struct.unpack_from('<iq',raw,off)
        tally[(fid,fpid)]+=1
    print(f, dict(tally))
