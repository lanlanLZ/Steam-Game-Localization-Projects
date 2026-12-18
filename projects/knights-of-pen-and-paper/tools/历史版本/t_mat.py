import UnityPy, json
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p); sf=env.file
o=sf.objects[2]; t=o.read_typetree()
print(type(t), list(t.keys()))
print("name",t.get('m_Name'),"shader",t.get('m_Shader'))
sp=t.get('m_SavedProperties')
print("saved keys",list(sp.keys()))
for k in sp:
    print(k, type(sp[k]))
te=sp['m_TexEnvs'][:3]
for e in te: print(json.dumps(e,default=str)[:300])
print("m_Floats[:2]",json.dumps(sp['m_Floats'][:2],default=str)[:300])
print("m_Colors[:2]",json.dumps(sp['m_Colors'][:2],default=str)[:300])
print("shader keywords",t.get('m_ShaderKeywords'), "lightmapflags", t.get('m_LightmapFlags'), "queue", t.get('m_CustomRenderQueue'))
