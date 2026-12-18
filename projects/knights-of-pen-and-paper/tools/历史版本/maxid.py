import UnityPy
p=r"__WORKSPACE__\build\new\knightspp_Data\resources.assets"
env=UnityPy.load(p); sf=env.file
ids=[o.path_id for o in sf.objects.values()]
print("count",len(ids),"max",max(ids),"min",min(ids))
print("types", set(o.type.name for o in sf.objects.values()))
