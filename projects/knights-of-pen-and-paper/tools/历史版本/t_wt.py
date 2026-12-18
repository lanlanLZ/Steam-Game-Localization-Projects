import UnityPy
from UnityPy.files.ObjectReader import ObjectReader
from UnityPy.helpers import TypeTreeHelper
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p); sf=env.file
o=sf.objects[70]
t=o.read_typetree()
print("keys",list(t.keys()))
node=o._get_typetree_node(None)
print("node",node.m_Type if hasattr(node,'m_Type') else type(node))
from UnityPy.streams import EndianBinaryWriter
w=EndianBinaryWriter(endian=o.reader.endian)
TypeTreeHelper.write_typetree(t,node,w,sf)
print("written",len(w.bytes))
