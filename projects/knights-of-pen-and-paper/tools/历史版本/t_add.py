import os, shutil, UnityPy
from UnityPy.files.ObjectReader import ObjectReader
src=r"__WORKSPACE__\build\new\knightspp_Data\resources.assets"
work=r"__WORKSPACE__\tmp2"; os.makedirs(work,exist_ok=True)
out=os.path.join(work,"out"); os.makedirs(out,exist_ok=True)
shutil.copy(src,os.path.join(work,"resources.assets"))
shutil.copy(src+".resS",os.path.join(work,"resources.assets.resS"))
env=UnityPy.load(os.path.join(work,"resources.assets"))
sf=env.file
o70=sf.objects[70]
raw=o70.get_raw_data()
new=ObjectReader(assets_file=sf, reader=o70.reader, path_id=900001, type_id=o70.type_id,
                 serialized_type=o70.serialized_type, class_id=o70.class_id, type=o70.type,
                 byte_start=0, byte_size=len(raw), is_destroyed=None, is_stripped=None, data=raw)
sf.objects[900001]=new
sf.mark_changed()
print("objects now", len(sf.objects))
env.save(pack="none", out_path=out)
print("saved", os.path.getsize(os.path.join(out,"resources.assets")), "src", os.path.getsize(src))
env2=UnityPy.load(os.path.join(out,"resources.assets"))
sf2=env2.file
print("reload objects", len(sf2.objects), "has new:", 900001 in sf2.objects)
if 900001 in sf2.objects:
    print("raw equal:", sf2.objects[900001].get_raw_data()==raw)
    t=sf2.objects[900001].read_typetree(); print("tree name", t.get('m_Name'))
