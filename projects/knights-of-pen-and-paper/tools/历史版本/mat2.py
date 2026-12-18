import UnityPy
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2 and o.type.name=='Material':
        d=o.read_typetree()
        print(d.keys())
        print(d.get('m_Name'), d.get('m_Shader'))
        for k,v in d.get('m_SavedProperties',{}).items():
            if k=='m_TexEnvs':
                for t in v:
                    print(t)
