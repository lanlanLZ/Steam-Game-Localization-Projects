import UnityPy,os,hashlib
base=r"__WORKSPACE__\build\new\knightspp_Data"
p=os.path.join(base,'resources.assets')
env=UnityPy.load(p)
m1={o.path_id:o.get_raw_data() for o in env.objects}
env.save()
env2=UnityPy.load(p)
m2={o.path_id:o.get_raw_data() for o in env2.objects}
print("counts",len(m1),len(m2))
same=sum(1 for k in m1 if m1[k]==m2.get(k))
print("identical",same,"of",len(m1))
diff=[k for k in m1 if m1[k]!=m2.get(k)][:5]
print("diff ids",diff,[ (len(m1[k]), len(m2.get(k,b''))) for k in diff])
print("ress size", os.path.getsize(os.path.join(base,'resources.assets.resS')))
