import UnityPy,json
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
objs={o.path_id:o for o in env.objects}
t=objs[70]
print("type",t.type.name,"has_typetree",t.serialized_type.node is not None)
try:
    tree=t.read_typetree()
    print("typetree OK, keys:",list(tree.keys())[:20])
    print({k:v for k,v in tree.items() if k!='image data'})
except Exception as e:
    print("typetree read fail",type(e).__name__,e)
print("env methods:",[m for m in dir(env) if 'save' in m.lower() or 'load' in m.lower()])
print("obj methods:",[m for m in dir(t) if 'tree' in m or 'save' in m])
