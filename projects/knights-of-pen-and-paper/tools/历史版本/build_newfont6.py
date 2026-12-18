import os, shutil, struct, re, sys
import UnityPy
from PIL import Image
from xml.etree import ElementTree as ET
from UnityPy.files.ObjectReader import ObjectReader
from UnityPy.export.Texture2DConverter import image_to_texture2d

SRC=r"__WORKSPACE__\backup_orig"
PATCHOLD=r"__USER_HOME__\Downloads\patch\knightspp_Data"
OUT=r"__WORKSPACE__\build\newfont6"
os.makedirs(OUT,exist_ok=True)
TEX,MAT,FONT=900001,900002,900004
def cjk_strip(s): return re.sub(r'(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]) +(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])','',s)

# --- resources.assets: texture + material + font + text
env=UnityPy.load(os.path.join(SRC,"resources.assets")); sf=env.file
big=Image.open(r"__WORKSPACE__\old_interface_exact.png").convert("RGBA"); sheet=big.crop((1024,0,2048,4096))
data,_=image_to_texture2d(sheet,4,flip=True)
resS=os.path.join(OUT,"resources.assets.resS")
shutil.copy(os.path.join(SRC,"resources.assets.resS"), resS)
sz=os.path.getsize(resS); off=(sz+15)//16*16
with open(resS,"ab") as f: f.write(b"\0"*(off-sz)); f.write(data)
print("resS off",off,"size",len(data))
o70=sf.objects[70]; t=o70.read_typetree()
t.update(m_Name='MunroFont',m_Width=1024,m_Height=4096,m_CompleteImageSize=len(data),m_MipCount=1,m_IsReadable=False,m_ImageCount=1,m_TextureFormat=4,m_TextureDimension=2)
t['image data']=b''; t['m_StreamData']={'path':'resources.assets.resS','offset':off,'size':len(data)}
tex=ObjectReader(assets_file=sf,reader=o70.reader,path_id=TEX,type_id=o70.type_id,serialized_type=o70.serialized_type,class_id=o70.class_id,type=o70.type,byte_start=0,byte_size=0,is_destroyed=None,is_stripped=None,data=None)
tex.save_typetree(t); sf.objects[TEX]=tex
o2=sf.objects[2]; mt=o2.read_typetree(); mt['m_Name']='MunroFont'
for n,v in mt['m_SavedProperties']['m_TexEnvs']:
    if n=='_MainTex': v['m_Texture']={'m_FileID':0,'m_PathID':TEX}
mat=ObjectReader(assets_file=sf,reader=o2.reader,path_id=MAT,type_id=o2.type_id,serialized_type=o2.serialized_type,class_id=o2.class_id,type=o2.type,byte_start=0,byte_size=0,is_destroyed=None,is_stripped=None,data=None)
mat.save_typetree(mt); sf.objects[MAT]=mat
old=open(r"__WORKSPACE__\old_uifont_raw.bin","rb").read()
fpos=48; nl=struct.unpack_from('<i',old,fpos+20)[0]; co=(fpos+24+nl+3)&~3
n=struct.unpack_from('<i',old,co)[0]; glyphs=[struct.unpack_from('<8i',old,co+4+32*i) for i in range(n)]
size,base=struct.unpack_from('<2i',old,fpos+4)
raw1192=sf.objects[1192].get_raw_data()
out=bytearray(raw1192[:32])+struct.pack('<iq',0,MAT)+struct.pack('<4f',0,0,1,1)+struct.pack('<i',0)
out+=struct.pack('<3i',size,base,1024)+struct.pack('<i',4096)+struct.pack('<i',0)+struct.pack('<i',len(glyphs))
for g in glyphs: out+=struct.pack('<8i',*g)
out+=struct.pack('<2i',0,0)+struct.pack('<iq',0,0)+struct.pack('<iq',0,0)
print('SKIP 1192 rewrite',len(out))
print("font",len(out),"glyphs",n)
# duplicate font as 900004 for scene-level labels (level2/sharedassets)
_f1192=sf.objects[1192]
_fnew=ObjectReader(assets_file=sf,reader=_f1192.reader,path_id=900004,type_id=_f1192.type_id,serialized_type=_f1192.serialized_type,class_id=_f1192.class_id,type=_f1192.type,byte_start=0,byte_size=0,is_destroyed=None,is_stripped=None,data=None)
_fnew.set_raw_data(bytes(out))
sf.objects[900004]=_fnew
print("duplicate font 900004",len(out))

def old_ta(name):
    d=open(os.path.join(PATCHOLD,"resources.assets"),'rb').read()
    i=d.find(name.encode()); ln=struct.unpack_from('<i',d,i-4)[0]; o=(i+ln+3)&~3
    sl=struct.unpack_from('<i',d,o)[0]
    return d[o+4:o+4+sl].decode('utf8')
oldmap={}
for nm in ['EN_Campaign_ArenaGladiators','EN_Campaign_WhereTheJourneyBegins','EN_Characters','EN_Chat','EN_DynamicDescriptions','EN_Generic','EN_Interface','EN_Items','EN_Places','EN_Skills']:
    for e in ET.fromstring(old_ta(nm)): oldmap[e.get('name')]=cjk_strip(e.text or '')
rep=0
for pid,o in list(sf.objects.items()):
    if o.type.name!='TextAsset': continue
    tt=o.read_typetree(); nm=tt['m_Name']
    if not nm.startswith('EN_') or nm.startswith('EN_Sheet'): continue
    root=ET.fromstring(tt['m_Script']); ch=0
    for e in root:
        k=e.get('name')
        if k in oldmap: e.text=oldmap[k]; ch+=1
    if not ch: continue
    body='<entries>\r\n'+''.join('<entry name="%s">%s</entry>\r\n'%(e.get('name'),(e.text or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')) for e in root)+'</entries>\r\n'
    tt['m_Script']=body; o.save_typetree(tt); rep+=ch
print("text replaced",rep)

def fix_labels(path,outdir,rep_ids=(1193,),target=1192,clear_mat=True,rep2=()):
    env=UnityPy.load(path); s=next(iter(env.files.values())); nf=nm=0
    for pid,o in s.objects.items():
        if o.type.name!='MonoBehaviour': continue
        r=o.get_raw_data()
        if len(r)<92: continue
        if struct.unpack_from('<iq',r,16)[1]!=401: continue
        fid,fp=struct.unpack_from('<iq',r,68); b=bytearray(r); ch=False
        if fp in rep_ids:
            struct.pack_into('<q',b,72,target); nf+=1; ch=True
        elif fp in rep2:
            struct.pack_into('<q',b,72,900004); nf+=1; ch=True
        mf,mp=struct.unpack_from('<iq',b,32)
        if clear_mat and (mf,mp)!=(0,0):
            b[32:44]=b'\0'*12; nm+=1; ch=True
        if ch: o.set_raw_data(bytes(b))
    s.mark_changed(); env.save(pack="none",out_path=outdir)
    print("fix",os.path.basename(path),"font",nf,"mat",nm)

_nf=_nm=0
for pid,o in sf.objects.items():
    if o.type.name!='MonoBehaviour': continue
    r=o.get_raw_data()
    if len(r)<92: continue
    if struct.unpack_from('<iq',r,16)[1]!=401: continue
    fid,fp=struct.unpack_from('<iq',r,68); b=bytearray(r); ch=False
    if fp in (1192,1193):
        struct.pack_into('<q',b,72,1192); _nf+=1; ch=True
    if (fid,fp)!=(0,0) and struct.unpack_from('<iq',b,32)!=(0,0):
        b[32:44]=b'\0'*12; _nm+=1; ch=True
    if ch: o.set_raw_data(bytes(b))
print("resources.assets labels font",_nf,"mat",_nm)
shutil.copy(os.path.join(SRC,"level1"),OUT)
fix_labels(os.path.join(SRC,"level2"),OUT,rep2=(1192,),clear_mat=False)
fix_labels(os.path.join(SRC,"sharedassets1.assets"),OUT,rep2=(1192,),clear_mat=False)
fix_labels(os.path.join(SRC,"sharedassets2.assets"),OUT,rep2=(1192,),clear_mat=False)
sf.mark_changed(); env.save(pack="none",out_path=OUT)
shutil.copy(resS,os.path.join(OUT,"resources.assets.resS"))
for f in sorted(os.listdir(OUT)): print("  ",f,os.path.getsize(os.path.join(OUT,f)))
