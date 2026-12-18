import UnityPy,os,pprint
base=r"__WORKSPACE__\build\new\knightspp_Data"
env=UnityPy.load(os.path.join(base,'resources.assets'))
o=[x for x in env.objects if x.path_id==70][0]
t=o.read_typetree()
pprint.pprint({k:(v if not isinstance(v,bytes) else f'<{len(v)} bytes>') for k,v in t.items() if k!='image data'})
print("has image data", 'image data' in t, len(t.get('image data',b'')))
