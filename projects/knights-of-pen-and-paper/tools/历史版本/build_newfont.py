import os, shutil, struct, re, sys, io
import UnityPy
from PIL import Image
from xml.etree import ElementTree as ET
from UnityPy.files.ObjectReader import ObjectReader
from UnityPy.export.Texture2DConverter import image_to_texture2d

GAME=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
PATCHOLD=r"__USER_HOME__\Downloads\patch\knightspp_Data"
OUT=r"__WORKSPACE__\build\newfont"
STAGE=r"__WORKSPACE__\build\stage3"
os.makedirs(OUT,exist_ok=True); os.makedirs(STAGE,exist_ok=True)
TEX,MAT,FONT=900001,900002,900004
FULL = "--font-only" not in sys.argv

def cjk_strip(s):
    return re.sub(r'(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]) +(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])','',s)

# 1) texture
for f in ("resources.assets","resources.assets.resS"):
    shutil.copy(os.path.join(GAME,f), os.path.join(STAGE,f))
big=Image.open(r"__WORKSPACE__\old_interface_exact.png").convert("RGBA")
sheet=big.crop((1024,0,2048,4096))
data,_=image_to_texture2d(sheet,4,flip=True)
resS=os.path.join(STAGE,"resources.assets.resS"); sz=os.path.getsize(resS); off=(sz+15)//16*16
with open(resS,"ab") as f:
    f.write(b"\0"*(off-sz)); f.write(data)
print("tex appended",off,len(data))

env=UnityPy.load(os.path.join(STAGE,"resources.assets")); sf=env.file
o70=sf.objects[70]; t=o70.read_typetree()
t.update(m_Name='MunroFont',m_Width=1024,m_Height=4096,m_CompleteImageSize=len(data),m_MipCount=1,
         m_IsReadable=False,m_ImageCount=1,m_TextureFormat=4,m_TextureDimension=2)
t['image data']=b''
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

old=open(r"__WORKSPACE__\old_uifont_raw.bin","rb").read()
fpos=48; nl=struct.unpack_from('<i',old,fpos+20)[0]; co=(fpos+24+nl+3)&~3
n=struct.unpack_from('<i',old,co)[0]
glyphs=[struct.unpack_from('<8i',old,co+4+32*i) for i in range(n)]
size,base=struct.unpack_from('<2i',old,fpos+4)
raw1192=sf.objects[1192].get_raw_data()
out=bytearray(raw1192[:32])+struct.pack('<iq',0,MAT)+struct.pack('<4f',0,0,1,1)+struct.pack('<i',0)
out+=struct.pack('<3i',size,base,1024)+struct.pack('<i',4096)+struct.pack('<i',0)
out+=struct.pack('<i',len(glyphs))
for g in glyphs: out+=struct.pack('<8i',*g)
out+=struct.pack('<2i',0,0)+struct.pack('<iq',0,0)+struct.pack('<iq',0,0)
uo=ObjectReader(assets_file=sf,reader=sf.objects[1192].reader,path_id=FONT,type_id=sf.objects[1192].type_id,
    serialized_type=sf.objects[1192].serialized_type,class_id=sf.objects[1192].class_id,type=sf.objects[1192].type,
    byte_start=0,byte_size=0,is_destroyed=None,is_stripped=None,data=None)
uo.set_raw_data(bytes(out)); sf.objects[FONT]=uo
print("uifont",len(out),"glyphs",n)

# 2) text merge
if FULL:
    def old_ta(name):
        d=open(os.path.join(PATCHOLD,"resources.assets"),'rb').read()
        i=d.find(name.encode()); ln=struct.unpack_from('<i',d,i-4)[0]; o=(i+ln+3)&~3
        sl=struct.unpack_from('<i',d,o)[0]
        return d[o+4:o+4+sl].decode('utf8')
    oldmap={}
    for nm in ['EN_Campaign_ArenaGladiators','EN_Campaign_WhereTheJourneyBegins','EN_Characters','EN_Chat',
               'EN_DynamicDescriptions','EN_Generic','EN_Interface','EN_Items','EN_Places','EN_Skills']:
        for e in ET.fromstring(old_ta(nm)):
            oldmap[e.get('name')]=cjk_strip(e.text or '')
    print("old entries",len(oldmap))
    rep=0
    for pid,o in list(sf.objects.items()):
        if o.type.name!='TextAsset': continue
        tt=o.read_typetree(); nm=tt['m_Name']
        if not nm.startswith('EN_') or nm.startswith('EN_Sheet'): continue
        root=ET.fromstring(tt['m_Script']); ch=0
        for e in root:
            k=e.get('name')
            if k in oldmap:
                e.text=oldmap[k]; ch+=1
        if ch==0:
            print("skip",nm); continue
        body='<entries>\r\n'+''.join('<entry name="%s">%s</entry>\r\n'%(e.get('name'),
            (e.text or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')) for e in root)+'</entries>\r\n'
        tt['m_Script']=body; o.save_typetree(tt); rep+=ch
        print("text",nm,ch)
    print("replaced",rep)
sf.mark_changed(); env.save(pack="none", out_path=OUT)
shutil.copy(resS, os.path.join(OUT,"resources.assets.resS"))

# 3) repoint labels 1192 -> FONT in all files
def repoint(path, name):
    env=UnityPy.load(path); s=next(iter(env.files.values())); cnt=0
    for pid,o in s.objects.items():
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        if len(raw)<92: continue
        fid,scr=struct.unpack_from('<iq',raw,16)
        if scr!=401: continue
        ff,fp=struct.unpack_from('<iq',raw,68)
        if fp!=1192: continue
        b=bytearray(raw); struct.pack_into('<q',b,72,FONT); o.set_raw_data(bytes(b)); cnt+=1
    if cnt: s.mark_changed(); env.save(pack="none",out_path=OUT)
    print("repoint",name,cnt)
    return cnt
total=0
for fn in ["sharedassets0.assets","sharedassets1.assets","sharedassets2.assets","level0","level1","level2"]:
    total+=repoint(os.path.join(GAME,fn),fn)
print("total labels repointed",total)
for f in sorted(os.listdir(OUT)): print("  ",f,os.path.getsize(os.path.join(OUT,f)))
