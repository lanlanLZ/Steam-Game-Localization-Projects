import struct, UnityPy
env=UnityPy.load(r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets")
sf=env.file
for pid,obj in list(sf.objects.items()):
    if obj.type.name!='TextAsset': continue
    t=obj.read_typetree()
    nm=t.get('m_Name'); sc=t.get('m_Script','')
    if nm.startswith('EN_'):
        print(pid, nm, len(sc), len(obj.get_raw_data()))
    if pid>200: break
