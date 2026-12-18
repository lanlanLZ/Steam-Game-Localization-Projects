import os, shutil, struct, re, sys, json
import UnityPy
from PIL import Image, ImageDraw, ImageFont
from xml.etree import ElementTree as ET
from UnityPy.export.Texture2DConverter import image_to_texture2d

SRC=r"__WORKSPACE__\backup_orig"
PATCHOLD=r"__USER_HOME__\Downloads\patch\knightspp_Data"
OUT=r"__WORKSPACE__\build\newfont18"
FONT_REG=r"__TOOLS_DIR__\字体\01_思源黑体\SourceHanSansSC-Regular.ttf"
ZH_JSON=r"__WORKSPACE__\dlc_zh.json"
os.makedirs(OUT,exist_ok=True)
W,H=2048,4096

def cjk_strip(s): return re.sub(r'(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]) +(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])','',s)

env=UnityPy.load(os.path.join(SRC,"resources.assets")); sf=env.file
ui=sf.objects[70].read().image.convert("RGBA")
canvas=Image.new("RGBA",(W,H),(0,0,0,0)); canvas.paste(ui,(0,0))

old=open(r"__WORKSPACE__\old_uifont_raw.bin","rb").read()
fpos=48; nl=struct.unpack_from('<i',old,fpos+20)[0]; co=(fpos+24+nl+3)&~3
n=struct.unpack_from('<i',old,co)[0]; og=[list(struct.unpack_from('<8i',old,co+4+32*i)) for i in range(n)]
size,base=struct.unpack_from('<2i',old,fpos+4)
chars=sorted(set(g[0] for g in og))
print("chars",len(chars),"size",size,"base",base)

f_cjk=ImageFont.truetype(FONT_REG,46)
f_asc=ImageFont.truetype(FONT_REG,40)
BASE_Y=40
def render(ch):
    is_asc = ch < 128
    f = f_asc if is_asc else f_cjk
    tw = int(f.getlength(chr(ch)))+8
    cell=Image.new("RGBA",(tw+16,84),(0,0,0,0))
    d=ImageDraw.Draw(cell)
    d.text((8,BASE_Y),chr(ch),font=f,fill=(255,255,255,255),anchor="ls",stroke_width=1,stroke_fill=(255,255,255,255))
    bb=cell.getbbox()
    if bb is None: return None
    l,t,r,b=bb
    img=cell.crop(bb)
    ox=l-8
    oy=-1-max(0,b-BASE_Y)
    adv=int(round(f.getlength(chr(ch))))
    return img,ox,oy,adv

regions=[(1024,0,1024,1024),(0,1024,2048,3072)]
st={'r':0,'x':0,'y':0,'sh':0}
def place(w,h):
    while True:
        if st['r']>=len(regions): return None
        rx,ry,rw,rh=regions[st['r']]
        if st['x']+w>rw:
            st['y']+=max(st['sh'],1); st['x']=0; st['sh']=0
        if st['y']+h>rh:
            st['r']+=1; st['x']=0; st['y']=0; st['sh']=0; continue
        pos=(rx+st['x'],ry+st['y']); st['x']+=w; st['sh']=max(st['sh'],h); return pos

newg=[]; fail=0
for ch in chars:
    r=render(ch)
    if r is None:
        newg.append([ch,0,0,1,1,0,0,max(1,int(round(46 if ch>=128 else 24)))]); continue
    img,ox,oy,adv=r
    w,h=img.size
    p=place(w,h)
    if p is None:
        fail+=1; print("packfail",ch); continue
    canvas.paste(img,p,img)
    newg.append([ch,p[0],p[1],w,h,ox,oy,adv])
print("packed",len(newg),"fail",fail)

data,_=image_to_texture2d(canvas,4,flip=True)
resS=os.path.join(OUT,"resources.assets.resS")
shutil.copy(os.path.join(SRC,"resources.assets.resS"), resS)
sz=os.path.getsize(resS); off=(sz+15)//16*16
with open(resS,"ab") as f: f.write(b"\0"*(off-sz)); f.write(data)
print("resS off",off,"size",len(data))
t70=sf.objects[70].read_typetree()
t70.update(m_Name='Interface',m_Width=W,m_Height=H,m_CompleteImageSize=len(data),m_MipCount=1,m_IsReadable=False,m_ImageCount=1,m_TextureFormat=4,m_TextureDimension=2)
t70['image data']=b''; t70['m_StreamData']={'path':'resources.assets.resS','offset':off,'size':len(data)}
sf.objects[70].save_typetree(t70)

raw=sf.objects[1192].get_raw_data()
out=bytearray(raw[:32])+struct.pack('<iq',0,2)+struct.pack('<4f',0,0,1,1)+struct.pack('<i',0)
out+=struct.pack('<3i',size,base,W)+struct.pack('<i',H)+struct.pack('<i',0)+struct.pack('<i',len(newg))
for g in newg: out+=struct.pack('<8i',*g)
out+=struct.pack('<2i',0,0)+struct.pack('<iq',0,0)+struct.pack('<iq',0,0)
sf.objects[1192].set_raw_data(bytes(out)); sf.mark_changed()

def old_ta(name):
    d=open(os.path.join(PATCHOLD,"resources.assets"),'rb').read()
    i=d.find(name.encode()); ln=struct.unpack_from('<i',d,i-4)[0]; o=(i+ln+3)&~3
    sl=struct.unpack_from('<i',d,o)[0]
    return d[o+4:o+4+sl].decode('utf8')
oldmap={}
for nm in ['EN_Campaign_ArenaGladiators','EN_Campaign_WhereTheJourneyBegins','EN_Characters','EN_Chat','EN_DynamicDescriptions','EN_Generic','EN_Interface','EN_Items','EN_Places','EN_Skills']:
    for e in ET.fromstring(old_ta(nm)): oldmap[e.get('name')]=cjk_strip(e.text or '')

zh={}
if os.path.exists(ZH_JSON):
    zh=json.load(open(ZH_JSON,encoding="utf8"))
print("extra translations",len(zh))
rep=0; extra=0
for pid,o in list(sf.objects.items()):
    if o.type.name!='TextAsset': continue
    tt=o.read_typetree(); nm=tt['m_Name']
    if not nm.startswith('EN_') or nm.startswith('EN_Sheet'): continue
    root=ET.fromstring(tt['m_Script']); ch=0
    for e in root:
        k=e.get('name')
        if k in oldmap: e.text=oldmap[k]; ch+=1
        elif k in zh: e.text=zh[k]; ch+=1; extra+=1
    if not ch: continue
    body='<entries>\r\n'+''.join('<entry name="%s">%s</entry>\r\n'%(e.get('name'),(e.text or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')) for e in root)+'</entries>\r\n'
    tt['m_Script']=body; o.save_typetree(tt); rep+=ch
print("text replaced",rep,"extra",extra)
env.save(pack="none", out_path=OUT)
canvas.save(r"__WORKSPACE__\nf18_canvas.png")
print("done", os.path.getsize(os.path.join(OUT,"resources.assets")))
