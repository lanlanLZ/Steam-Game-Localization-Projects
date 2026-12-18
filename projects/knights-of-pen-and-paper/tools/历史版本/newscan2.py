import UnityPy,struct,os,glob
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
cls={}
env=UnityPy.load(os.path.join(base,"globalgamemanagers.assets"))
for o in env.objects:
    if o.type.name=='MonoScript':
        try: cls[o.path_id]=o.read().m_ClassName
        except Exception: pass
for f in sorted(glob.glob(os.path.join(base,"*.assets"))):
    fn=os.path.basename(f)
    if fn=="globalgamemanagers.assets": continue
    env=UnityPy.load(f)
    sf=list(env.files.values())[0]
    ext={}
    for i,e in enumerate(sf.externals): ext[i+1]=os.path.basename(e.path)
    res={}
    for o in env.objects:
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        fid=struct.unpack_from('<i',raw,16)[0]; pid=struct.unpack_from('<q',raw,20)[0]
        tgt=ext.get(fid,'?')
        c=cls.get(pid,'?') if tgt=='globalgamemanagers.assets' else '?'+str(pid)+'@'+str(tgt)
        res.setdefault(c,[]).append((o.path_id,len(raw)))
    print(fn,"ext",ext)
    for c,v in sorted(res.items(),key=lambda kv:-len(kv[1]))[:12]:
        print("   ",c,len(v),v[:2])
    for c,v in res.items():
        if 'UIFont' in str(c) or 'Atlas' in str(c): print("   *",c,len(v),v[:3])
