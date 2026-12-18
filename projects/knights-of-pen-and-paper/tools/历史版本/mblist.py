import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
mono={}
for o in env.objects:
    if o.type.name=='MonoScript':
        try:
            d=o.read()
            mono[o.path_id]=(d.m_ClassName, getattr(d,'m_Namespace',''), d.m_Name)
        except Exception as e:
            mono[o.path_id]=('ERR',str(e),'')
print("monoscripts",len(mono))
print({k:v for k,v in list(mono.items())[:10]})
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    go=struct.unpack_from('<ii',raw,0)
    en=raw[8]
    sc=struct.unpack_from('<ii',raw,12)
    print(o.path_id,len(raw),go,en,sc, mono.get(sc[1]))
