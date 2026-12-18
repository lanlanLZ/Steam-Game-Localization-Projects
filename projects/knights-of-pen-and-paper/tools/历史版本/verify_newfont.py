import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
O=r"__WORKSPACE__\build\newfont"
env=UnityPy.load(r"__WORKSPACE__\build\newfont\resources.assets") if False else UnityPy.load(O+r"\resources.assets")
sf=env.file
print("objects",len(sf.objects),"ids",[(i,sf.objects[i].type.name) for i in (900001,900002,900004) if i in sf.objects])
print("tex tree w/h",sf.objects[900001].read_typetree()['m_Width'],sf.objects[900001].read_typetree()['m_Height'])
mo=sf.objects[2].read_typetree()
for n,v in mo['m_SavedProperties']['m_TexEnvs']:
    if n=='_MainTex': print("mat2 _MainTex",v['m_Texture'])
mo2=sf.objects[900002].read_typetree()
for n,v in mo2['m_SavedProperties']['m_TexEnvs']:
    if n=='_MainTex': print("mat900002 _MainTex",v['m_Texture'])
for pid,o in sf.objects.items():
    if o.type.name=='TextAsset':
        t=o.read_typetree()
        if t['m_Name']=='EN_Interface':
            print("EN_Interface has 音效:", "音效" in t['m_Script'], "has spaced:", "音 效" in t['m_Script'])
env2=UnityPy.load(O+r"\level1"); s2=next(iter(env2.files.values()))
c=0
for pid,o in s2.objects.items():
    if o.type.name!='MonoBehaviour': continue
    r=o.get_raw_data()
    if len(r)<92: continue
    if struct.unpack_from('<iq',r,16)[1]!=401: continue
    f=struct.unpack_from('<iq',r,68)
    if c<3: print("level1 label",pid,"font",f)
    c+=1
print("level1 labels",c)
