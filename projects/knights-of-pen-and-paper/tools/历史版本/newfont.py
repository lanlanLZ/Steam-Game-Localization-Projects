import UnityPy,struct,os,glob
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
files=sorted(glob.glob(os.path.join(base,"*.assets")))
print(files)
tbl={}
for f in files:
    env=UnityPy.load(f)
    for o in env.objects:
        if o.type.name=='MonoScript':
            try:
                d=o.read(); tbl[(os.path.basename(f),o.path_id)]=d.m_ClassName
            except Exception as e: pass
print("monoscripts",len(tbl))
uf=[k for k,v in tbl.items() if v=='UIFont']; ua=[k for k,v in tbl.items() if v=='UIAtlas']
print("UIFont scripts",uf,"UIAtlas",ua)
