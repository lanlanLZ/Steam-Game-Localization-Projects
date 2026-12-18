import UnityPy,struct,os,collections
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
env=UnityPy.load(os.path.join(base,'globalgamemanagers.assets'))
tbl={}
for o in env.objects:
    if o.type.name=='MonoScript':
        try:
            d=o.read(); tbl[o.path_id]=(d.m_ClassName, getattr(d,'m_AssemblyName',''))
        except Exception as e: pass
print("total",len(tbl))
print([ (k,v) for k,v in tbl.items() if 'Label' in str(v[0]) ][:5])
print([ (k,v) for k,v in tbl.items() if 'Font' in str(v[0]) ][:5])
env=UnityPy.load(os.path.join(base,'level1'))
c=collections.Counter()
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    fid,pid=struct.unpack_from('<iq',raw,12)
    c[(fid,pid)]+=1
for k,v in c.most_common(10):
    print(k,v,tbl.get(k[1]))
