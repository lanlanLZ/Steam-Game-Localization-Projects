import UnityPy,struct,os
base=r"__USER_HOME__\Downloads\patch\knightspp_Data"
tbl={}
for f in ['sharedassets0.assets','resources.assets']:
    p=os.path.join(base,f)
    env=UnityPy.load(p)
    for o in env.objects:
        if o.type.name!='MonoScript': continue
        try:
            d=o.read()
            tbl[o.path_id]=(d.m_ClassName,getattr(d,'m_Namespace',''))
        except Exception as e:
            tbl[o.path_id]=('ERR',str(e))
print("monoscripts",len(tbl))
sel={19,83,59,33,137}
print({k:tbl.get(k) for k in sel})
for f in ['sharedassets1.assets']:
    env=UnityPy.load(os.path.join(base,f))
    seen={}
    for o in env.objects:
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        sc=struct.unpack_from('<ii',raw,12)[1]
        seen.setdefault(tbl.get(sc,('?',))[0],[]).append((o.path_id,len(raw)))
    for k,v in sorted(seen.items(), key=lambda kv:-len(kv[1])):
        print(k,len(v),v[:3])
