import os, shutil, struct, sys, io
import UnityPy
from PIL import Image
from xml.etree import ElementTree as ET
from UnityPy.files.ObjectReader import ObjectReader
from UnityPy.export.Texture2DConverter import image_to_texture2d

GAME = r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
PRISTINE = r"__WORKSPACE__\backup"
OUT = r"__WORKSPACE__\build\new2"
STAGE = r"__WORKSPACE__\build\stage2"
os.makedirs(OUT, exist_ok=True); os.makedirs(STAGE, exist_ok=True)
for f in ("resources.assets","resources.assets.resS"):
    shutil.copy(os.path.join(PRISTINE,f), os.path.join(STAGE,f))

TEX, MAT, FONT = 900001, 900002, 900004
big = Image.open(r"__WORKSPACE__\old_interface_exact.png").convert("RGBA")
sheet = big.crop((1024,0,2048,4096))
data,_ = image_to_texture2d(sheet,4,flip=True)
resS = os.path.join(STAGE,"resources.assets.resS"); sz=os.path.getsize(resS); off=(sz+15)//16*16
with open(resS,"ab") as f:
    f.write(b"\0"*(off-sz)); f.write(data)
print("tex appended at",off,len(data))

env = UnityPy.load(os.path.join(STAGE,"resources.assets"))
sf = env.file
o70 = sf.objects[70]
t = o70.read_typetree()
t.update(m_Name='MunroFont', m_Width=1024, m_Height=4096, m_CompleteImageSize=len(data),
         m_MipCount=1, m_IsReadable=False, m_ImageCount=1, m_TextureFormat=4, m_TextureDimension=2,
         **{'image data': b''})
t['m_StreamData']={'path':'resources.assets.resS','offset':off,'size':len(data)}
tex=ObjectReader(assets_file=sf,reader=o70.reader,path_id=TEX,type_id=o70.type_id,
    serialized_type=o70.serialized_type,class_id=o70.class_id,type=o70.type,byte_start=0,
    byte_size=0,is_destroyed=None,is_stripped=None,data=None)
tex.save_typetree(t); sf.objects[TEX]=tex

o2=sf.objects[2]; mt=o2.read_typetree(); mt['m_Name']='MunroFont'
for n,v in mt['m_SavedProperties']['m_TexEnvs']:
    if n=='_MainTex': v['m_Texture']={'m_FileID':0,'m_PathID':TEX}
mat=ObjectReader(assets_file=sf,reader=o2.reader,path_id=MAT,type_id=o2.type_id,
    serialized_type=o2.serialized_type,class_id=o2.class_id,type=o2.type,byte_start=0,
    byte_size=0,is_destroyed=None,is_stripped=None,data=None)
mat.save_typetree(mt); sf.objects[MAT]=mat
print("tex/mat", len(tex.get_raw_data()), len(mat.get_raw_data()))

# --- new UIFont 900004 = copy of 1192 raw with rewritten font block
old = open(r"__WORKSPACE__\old_uifont_raw.bin","rb").read()
f0=32+8+16   # 24 header? old uses 24; easier: read from old file
# old UIFont raw: header 24, mMat 8 at 24, uv 16 at 32 -> font at 48
of=old
fpos=48
nl=struct.unpack_from('<i',of,fpos+20)[0]
co=(fpos+24+nl+3)&~3
n=struct.unpack_from('<i',of,co)[0]
glyphs=[struct.unpack_from('<8i',of,co+4+32*i) for i in range(n)]
size,base=struct.unpack_from('<2i',of,fpos+4)
print("old glyphs",n,size,base)

raw1192 = sf.objects[1192].get_raw_data()
out=bytearray(raw1192[:32])
out+=struct.pack('<iq',0,MAT)
out+=struct.pack('<4f',0,0,1,1)
out+=struct.pack('<i',0)
out+=struct.pack('<3i',size,base,1024)+struct.pack('<i',4096)
out+=struct.pack('<i',0)
out+=struct.pack('<i',len(glyphs))
for g in glyphs: out+=struct.pack('<8i',*g)
out+=struct.pack('<2i',0,0)
out+=struct.pack('<iq',0,0)
out+=struct.pack('<iq',0,0)
uo=ObjectReader(assets_file=sf,reader=sf.objects[1192].reader,path_id=FONT,type_id=sf.objects[1192].type_id,
    serialized_type=sf.objects[1192].serialized_type,class_id=sf.objects[1192].class_id,type=sf.objects[1192].type,
    byte_start=0,byte_size=0,is_destroyed=None,is_stripped=None,data=None)
uo.set_raw_data(bytes(out)); sf.objects[FONT]=uo
print("new uifont",len(out))

# --- EN_Interface: System_Music -> Chinese
for pid,o in list(sf.objects.items()):
    if o.type.name!='TextAsset': continue
    tt=o.read_typetree()
    if tt['m_Name']!='EN_Interface': continue
    root=ET.fromstring(tt['m_Script'])
    hit=False
    for e in root:
        if e.get('name')=='System_Music':
            e.text='音乐测试'; hit=True
    body='<entries>\r\n'+''.join('<entry name="%s">%s</entry>\r\n'%(e.get('name'), (e.text or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')) for e in root)+'</entries>\r\n'
    tt['m_Script']=body; o.save_typetree(tt)
    print("EN_Interface patched", hit, len(body))

sf.mark_changed(); env.save(pack="none",out_path=OUT)
shutil.copy(resS, os.path.join(OUT,"resources.assets.resS"))

# --- level2: restore marker texts, repoint 3867 -> 900004
lp=os.path.join(GAME,"level2")
env2=UnityPy.load(lp); sf2=next(iter(env2.files.values()))
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8','replace'); o=(o+n+3)&~3
    return s,o
restore={3550:'System',3867:'MUSIC\n',3195:'AUDIO'}
for pid,txt in restore.items():
    o=sf2.objects[pid]; r=o.get_raw_data()
    b=txt.encode(); out2=r[:80]+struct.pack('<i',len(b))+b
    out2+=b'\0'*((4-len(out2)%4)%4)
    o.set_raw_data(out2)
o=sf2.objects[3867]; r=bytearray(o.get_raw_data())
struct.pack_into('<q', r, 72, FONT)   # mFont pathID at 68+4
o.set_raw_data(bytes(r))
env2.save(pack="none",out_path=OUT)
print("level2 saved")
