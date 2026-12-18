import os, shutil, struct, UnityPy
src=r"__WORKSPACE__\build\new\knightspp_Data\resources.assets"
tmp=r"__WORKSPACE__\tmp\resources.assets"
os.makedirs(os.path.dirname(tmp),exist_ok=True)
# also need .resS alongside for streaming
shutil.copy(src,tmp)
shutil.copy(src+".resS", tmp+".resS")
env=UnityPy.load(tmp)
sf=env.file
o70=sf.objects[70]
print("o70 type", o70.type, "type_id", o70.type_id, "size", o70.byte_size)
raw=o70.get_raw_data()
print("raw len", len(raw), "serialized_type", o70.serialized_type.node.m_Type if o70.serialized_type.node else None)
print("has typetree", o70.serialized_type.node is not None)
# try read typetree
try:
    tree=o70.read_typetree()
    print("typetree ok, keys:", list(tree.keys())[:20])
except Exception as e:
    print("read_typetree fail", e)
