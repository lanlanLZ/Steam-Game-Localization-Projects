import UnityPy,struct,os,glob
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
cls={}
env=UnityPy.load(os.path.join(base,"globalgamemanagers.assets"))
for o in env.objects:
    if o.type.name=='MonoScript':
        try: cls[o.path_id]=o.read().m_ClassName
        except Exception: pass
print("classes",len(cls), "UIFont id",[k for k,v in cls.items() if v=='UIFont'],"UIAtlas",[k for k,v in cls.items() if v=='UIAtlas'])
for f in sorted(glob.glob(os.path.join(base,"*.assets"))):
    fn=os.path.basename(f)
    if fn=="globalgamemanagers.assets": continue
    env=UnityPy.load(f)
    ext={}
    sf=env.files[fn]
    for i,e in enumerate(sf.externals):
        ext[i+1]=os.path.basename(e.path)
    res={}
    for o in env.objects:
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        fid=struct.unpack_from('<i',raw,16)[0]; pid=struct.unpack_from('<q',raw,20)[0]
        tgt=ext.get(fid,'?')
        c=cls.get(pid,'?') if tgt=='globalgamemanagers.assets' else '?'
        res.setdefault(c,[]).append((o.path_id,len(raw),tgt,pid))
    print(fn,"externals",ext)
    for c,v in sorted(res.items(),key=lambda kv:-len(kv[1])):
        print("   ",c,len(v),v[:2])
