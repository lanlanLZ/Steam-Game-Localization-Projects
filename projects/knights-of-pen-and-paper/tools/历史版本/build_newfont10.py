import os, struct, io, sys, re, shutil
import numpy as np
import UnityPy
from PIL import Image
from xml.etree import ElementTree as ET
from UnityPy.files.ObjectReader import ObjectReader
from UnityPy.export.Texture2DConverter import image_to_texture2d

SRC=r"__WORKSPACE__\backup_orig"
OUT=r"__WORKSPACE__\build\newfont10"
os.makedirs(OUT,exist_ok=True)
TEX=900001
env=UnityPy.load(os.path.join(SRC,"resources.assets")); sf=env.file
o70=sf.objects[70]

old=Image.open(r"__WORKSPACE__\new_interface.png").convert("RGBA")   # 1024x1024
sheet=Image.open(r"__WORKSPACE__\old_interface_exact.png").convert("RGBA").crop((1024,0,2048,4096))
comp=Image.new("RGBA",(2048,4096),(0,0,0,0))
comp.paste(old,(0,0)); comp.paste(sheet,(1024,0))
data,_=image_to_texture2d(comp,4,"StandaloneWindows64",None,flip=True)
print("texbytes",len(data))
t=o70.read_typetree()
t.update(m_Name='Interface',m_Width=2048,m_Height=4096,m_CompleteImageSize=len(data),m_MipCount=1,m_IsReadable=False,m_ImageCount=1,m_TextureFormat=4,m_TextureDimension=2)
t['image data']=data; t['m_StreamData']={'path':'','offset':0,'size':0}
tex=ObjectReader(assets_file=sf,reader=o70.reader,path_id=TEX,type_id=o70.type_id,serialized_type=o70.serialized_type,class_id=o70.class_id,type=o70.type,byte_start=0,byte_size=0,is_destroyed=None,is_stripped=None,data=None)
tex.save_typetree(t); sf.objects[TEX]=tex

o2=sf.objects[2]; mt=o2.read_typetree()
for n,v in mt['m_SavedProperties']['m_TexEnvs']:
    if n=='_MainTex': v['m_Texture']={'m_FileID':0,'m_PathID':TEX}
o2.save_typetree(mt)

oa=sf.objects[1190]; r=bytearray(oa.get_raw_data())
cnt=struct.unpack_from('<i',r,44)[0]; pos=48
for i in range(cnt):
    ln=struct.unpack_from('<i',r,pos)[0]; name=r[pos+4:pos+4+ln].decode('utf-8','replace')
    p=(pos+4+ln+3)&~3
    if name=='Munro':
        struct.pack_into('<4f',r,p,1024.0,0.0,1024.0,4096.0)
        struct.pack_into('<4f',r,p+16,1024.0,0.0,1024.0,4096.0)
    pos=p+48
oa.set_raw_data(bytes(r))

# font 1192 = old font data (Munro, tex 1024x4096) but atlas -> 1190, mat -> (0,2)
oldraw=open(r"__WORKSPACE__\old_uifont_raw.bin","rb").read()
fpos=48; nl=struct.unpack_from('<i',oldraw,fpos+20)[0]; co=(fpos+24+nl+3)&~3
n=struct.unpack_from('<i',oldraw,co)[0]
glyphs=[struct.unpack_from('<8i',oldraw,co+4+32*i) for i in range(n)]
size,base=struct.unpack_from('<2i',oldraw,fpos+4)
cur=sf.objects[1192].get_raw_data()
out=bytearray(cur[:32])+struct.pack('<iq',0,2)+struct.pack('<4f',-0.001953125,-0.21972659,0.5,0.5)+struct.pack('<i',0)
out+=struct.pack('<3i',size,base,1024)+struct.pack('<i',4096)+struct.pack('<i',5)+b"Munro"
pad=(4-(len(out)%4))%4; out+=b'\0'*pad
out+=struct.pack('<i',n)
for g in glyphs: out+=struct.pack('<8i',*g)
out+=struct.pack('<2i',0,0)+struct.pack('<iq',0,1190)+struct.pack('<iq',0,0)
sf.objects[1192].set_raw_data(bytes(out)); sf.mark_changed()
print("font bytes",len(out),"glyphs",n)

def cjk_strip(s): return re.sub(r'(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]) +(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])','',s)
PATCHOLD=r"__USER_HOME__\Downloads\patch\knightspp_Data"
d=open(os.path.join(PATCHOLD,"resources.assets"),'rb').read()
def old_ta(name):
    i=d.find(name.encode()); ln=struct.unpack_from('<i',d,i-4)[0]; o=(i+ln+3)&~3
    sl=struct.unpack_from('<i',d,o)[0]; return d[o+4:o+4+sl].decode('utf8')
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
    nb='<entries>\r\n'+''.join('<entry name="%s">%s</entry>\r\n'%(e.get('name'),(e.text or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')) for e in root)+'</entries>\r\n'
    tt['m_Script']=nb; o.save_typetree(tt); rep+=ch
try:
    for pid,o in list(sf.objects.items()):
        if o.type.name!='TextAsset': continue
        tt=o.read_typetree(); nm=tt['m_Name']
        if nm!='EN_Interface': continue
        root=ET.fromstring(tt['m_Script'])
        for e in root:
            if e.get('name')=='System_Title': e.text='AB'
            if e.get('name')=='System_Music': e.text='\u97f3'
        nb='<entries>\r\n'+''.join('<entry name="%s">%s</entry>\r\n'%(e.get('name'),(e.text or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')) for e in root)+'</entries>\r\n'
        tt['m_Script']=nb; o.save_typetree(tt); print("marker set")
except Exception as ex: print("marker fail",ex)
print("text replaced",rep)
sf.mark_changed(); env.save(pack="none",out_path=OUT)
shutil.copy(os.path.join(SRC,"resources.assets.resS"),os.path.join(OUT,"resources.assets.resS"))
for f in sorted(os.listdir(OUT)): print(" ",f,os.path.getsize(os.path.join(OUT,f)))
