import UnityPy,os,hashlib
base=r"__WORKSPACE__\build\new\knightspp_Data"
p=os.path.join(base,'resources.assets')
print("before",os.path.getsize(p), hashlib.md5(open(p,'rb').read()).hexdigest())
env=UnityPy.load(p)
n=len(env.objects); print("objects",n)
env.save()
print("after",os.path.getsize(p), hashlib.md5(open(p,'rb').read()).hexdigest())
env2=UnityPy.load(p)
print("reload objects",len(env2.objects))
ok=0
for o in list(env.objects)[:40]:
    o2=env2.objects[o.path_id]
    a=o.get_raw_data(); b=o2.get_raw_data()
    if a==b: ok+=1
print("identical",ok,"/40")
d=[x for x in env2.objects if x.path_id==70][0].read()
print("tex70",d.m_Width,d.m_Height,len(d.image.tobytes()))
