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
    tally=collections.Counter(); n=0
    for o in env.objects:
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        fid,pid=struct.unpack_from('<iq',raw,16)
        if tbl.get(pid)!='UILabel': continue
        n+=1
        nl=struct.unpack_from('<i',raw,28)[0]; off=32+nl; off=(off+3)//4*4
        ff,ffp=struct.unpack_from('<iq',raw,off)
        tally[(ff,ffp)]+=1
    print(f,"labels",n, dict(tally))
