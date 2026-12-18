import os, shutil, struct, re, json
import UnityPy
from PIL import Image, ImageDraw, ImageFont
from xml.etree import ElementTree as ET
from UnityPy.export.Texture2DConverter import image_to_texture2d

SRC=r"__PROJECT_ROOT__\06_备份\backup_orig"
PATCHOLD=r"__USER_HOME__\Downloads\patch\knightspp_Data"
ZH_FINAL=r"__PROJECT_ROOT__\03_构建输入\zh_final"
OUT=r"__PROJECT_ROOT__\04_构建产物\newfont19"
FONT_REG=r"__TOOLS_DIR__\字体\01_思源黑体\SourceHanSansSC-Regular.ttf"
ZH_JSON=r"__PROJECT_ROOT__\03_构建输入\dlc_zh.json"
OVERRIDE={"Campaign_Duration":"第","CampaignComplete_Days":"天"}
os.makedirs(OUT,exist_ok=True)
W,H=2048,4096
def cjk_strip(s): return re.sub(r'(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]) +(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])','',s)

env=UnityPy.load(os.path.join(SRC,"resources.assets")); sf=env.file
ui=sf.objects[70].read().image.convert("RGBA")

def old_ta(name):
    d=open(os.path.join(PATCHOLD,"resources.assets"),'rb').read()
    i=d.find(name.encode()); ln=struct.unpack_from('<i',d,i-4)[0]; o=(i+ln+3)&~3
    sl=struct.unpack_from('<i',d,o)[0]
    return d[o+4:o+4+sl].decode('utf8')
FROZEN=os.path.exists(os.path.join(ZH_FINAL,"EN_Interface.xml"))
print("frozen inputs:",FROZEN)
def frozen_ta(name):
    p=os.path.join(ZH_FINAL,name+".xml")
    return open(p,encoding="utf8",newline="").read() if os.path.exists(p) else None
oldmap={}
if not FROZEN:
    for nm in ['EN_Campaign_ArenaGladiators','EN_Campaign_WhereTheJourneyBegins','EN_Characters','EN_Chat','EN_DynamicDescriptions','EN_Generic','EN_Interface','EN_Items','EN_Places','EN_Skills']:
        for e in ET.fromstring(old_ta(nm)): oldmap[e.get('name')]=cjk_strip(e.text or '')
zh=json.load(open(ZH_JSON,encoding="utf8")) if os.path.exists(ZH_JSON) else {}
print("zh extra",len(zh))

# pass 1: merge + collect chars
assets=[]
chars=set(chr(i) for i in range(32,127))
rep=0; extra=0; miss=0
for pid,o in list(sf.objects.items()):
    if o.type.name!='TextAsset': continue
    tt=o.read_typetree(); nm=tt['m_Name']
    if not nm.startswith('EN_') or nm.startswith('EN_Sheet'): continue
    fz=frozen_ta(nm) if FROZEN else None
    if fz is not None:
        root=ET.fromstring(fz); ch=0
        for e in root:
            ch+=1
            if e.text: chars.update(e.text)
        assets.append((o,fz)); rep+=ch; extra+=ch
        continue
    root=ET.fromstring(tt['m_Script']); ch=0
    for e in root:
        k=e.get('name')
        if k in OVERRIDE: e.text=OVERRIDE[k]; ch+=1
        elif k in oldmap: e.text=oldmap[k]; ch+=1
        elif k in zh: e.text=zh[k]; ch+=1; extra+=1
        else: miss+=1
        if e.text: chars.update(e.text)
    if not ch: continue
    body='<entries>\r\n'+''.join('<entry name="%s">%s</entry>\r\n'%(e.get('name'),(e.text or '').replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')) for e in root)+'</entries>\r\n'
    assets.append((o,body)); rep+=ch
print("merged",rep,"extra",extra,"untranslated",miss,"chars",len(chars))

# glyphs
f_cjk=ImageFont.truetype(FONT_REG,46); f_asc=ImageFont.truetype(FONT_REG,40)
ASC=f_cjk.getmetrics()[0]
BASE_Y=ASC
def render(ch):
    c=ord(ch)
    is_asc = c < 128
    f = f_asc if is_asc else f_cjk
    tw = int(f.getlength(ch))+8
    cell=Image.new("RGBA",(tw+16,120),(0,0,0,0))
    ImageDraw.Draw(cell).text((8,BASE_Y),ch,font=f,fill=(255,255,255,255),anchor="ls")
    bb=cell.getbbox()
    if bb is None: return None
    l,t,r,b=bb
    return cell.crop(bb), l-8, t, int(round(f.getlength(ch)))
canvas=Image.new("RGBA",(W,H),(0,0,0,0)); canvas.paste(ui,(0,0))
regions=[(1024,0,1024,1024),(0,1024,2048,3072)]
st={'r':0,'x':0,'y':0,'sh':0}
def place(w,h):
    while True:
        if st['r']>=len(regions): return None
        rx,ry,rw,rh=regions[st['r']]
        if st['x']+w>rw: st['y']+=max(st['sh'],1); st['x']=0; st['sh']=0
        if st['y']+h>rh: st['r']+=1; st['x']=0; st['y']=0; st['sh']=0; continue
        pos=(rx+st['x'],ry+st['y']); st['x']+=w; st['sh']=max(st['sh'],h); return pos
size,base=52,34
newg=[]; fail=0
for ch in sorted(chars):
    r=render(ch)
    if r is None: continue
    img,ox,oy,adv=r; w,h=img.size
    p=place(w,h)
    if p is None: fail+=1; continue
    canvas.paste(img,p,img); newg.append([ord(ch),p[0],p[1],w,h,ox,oy,adv])
# gold coin glyph for '&' (pixel-accurate from original game screenshot)
_coin=Image.open(r"__PROJECT_ROOT__\03_构建输入\coin_glyph.png").convert("RGBA")
newg=[_g for _g in newg if _g[0]!=38]
_cp=place(_coin.width,_coin.height)
if _cp is not None:
    canvas.paste(_coin,_cp,_coin)
    _d9=next(_g for _g in newg if _g[0]==57)
    _oy=_d9[6]+_d9[4]-_coin.height
    newg.append([38,_cp[0],_cp[1],_coin.width,_coin.height,0,_oy,30])
# whitespace glyphs (no ink, but NGUI needs advance)
newg.append([32, 2044, 4092, 1, 1, 0, 0, int(round(f_asc.getlength(' ')))])
newg.append([0x3000, 2044, 4092, 1, 1, 0, 0, int(round(f_cjk.getlength('\u3000')))])
print("glyphs",len(newg),"fail",fail)

for _dx in range(2044,2046):
    for _dy in range(4092,4094): canvas.putpixel((_dx,_dy),(0,0,0,0))
data,_=image_to_texture2d(canvas,4,flip=True)
resS=os.path.join(OUT,"resources.assets.resS")
shutil.copy(os.path.join(SRC,"resources.assets.resS"), resS)
sz=os.path.getsize(resS); off=(sz+15)//16*16
with open(resS,"ab") as f: f.write(b"\0"*(off-sz)); f.write(data)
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
for o,body in assets:
    tt=o.read_typetree(); tt['m_Script']=body; o.save_typetree(tt)
env.save(pack="none", out_path=OUT)
canvas.save(r"__PROJECT_ROOT__\08_素材\nf19_canvas.png")
print("saved", os.path.getsize(os.path.join(OUT,"resources.assets")), "texture", len(data))
