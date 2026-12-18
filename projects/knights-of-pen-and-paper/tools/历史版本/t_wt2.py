import UnityPy, copy, traceback
from UnityPy.files.ObjectReader import ObjectReader
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p); sf=env.file
o=sf.objects[70]
base=o.read_typetree()
print("orig stream",base['m_StreamData'], "imgdata type",type(base['image data']), len(base['image data']))
def trial(name, mod):
    t=copy.deepcopy(base); mod(t)
    try:
        d=o.save_typetree(t)
        print(name,"->",len(d))
    except Exception as e:
        print(name,"EXC",repr(e)); traceback.print_exc()
trial("nochange", lambda t: None)
trial("name", lambda t: t.__setitem__('m_Name','MunroFont'))
trial("size", lambda t: (t.__setitem__('m_Width',1024), t.__setitem__('m_Height',4096)))
trial("stream", lambda t: t.__setitem__('m_StreamData',{'path':'resources.assets.resS','offset':54673408,'size':16777216}))
trial("imgempty", lambda t: t.__setitem__('image data', b''))
