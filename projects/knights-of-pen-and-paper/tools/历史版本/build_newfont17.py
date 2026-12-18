import os, shutil, struct, re, sys
import UnityPy
from PIL import Image, ImageFilter
from xml.etree import ElementTree as ET
from UnityPy.files.ObjectReader import ObjectReader
from UnityPy.export.Texture2DConverter import image_to_texture2d

SRC=r"__WORKSPACE__\backup_orig"
PATCHOLD=r"__USER_HOME__\Downloads\patch\knightspp_Data"
OUT=r"__WORKSPACE__\build\newfont17"
os.makedirs(OUT,exist_ok=True)
W,H=2048,4096
def cjk_strip(s): return re.sub(r'(?<=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]) +(?=[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef])','',s)

env=UnityPy.load(os.path.join(SRC,"resources.assets")); sf=env.file
old_img=Image.open(r"__WORKSPACE__\old_interface_exact.png").convert("RGBA")   # 2048x4096, glyphs at x+1024
ui=sf.objects[70].read().image   # 1024x1024 interface (PIL, top-down)
canvas=Image.new("RGBA",(W,H),(0,0,0,0))
canvas.paste(ui,(0,0))     # old ui content stays at same pixel coords (top-left)

# glyph table of the old font
old=open(r"__WORKSPACE__\old_uifont_raw.bin","rb").read()
fpos=48; nl=struct.unpack_from('<i',old,fpos+20)[0]; co=(fpos+24+nl+3)&~3
n=struct.unpack_from('<i',old,co)[0]; glyphs=[list(struct.unpack_from('<8i',old,co+4+32*i)) for i in range(n)]
size,base=struct.unpack_from('<2i',old,fpos+4)
print("glyphs",n,"size",size,"base",base)

# shelf packers: region A right column of top half, region B bottom half
regions=[(1024,0,1024,1024),(0,1024,2048,3072)]
state={'r':0,'x':0,'y':0}
def place(w,h):
    while True:
        if state['r']>=len(regions): return None
        rx,ry,rw,rh=regions[state['r']]
        if state['x']+w>rw:
            state['y']+=state['sh'] if 'sh' in state else h
            state['x']=0
        if state['y']+h>rh:
            state['r']+=1; state['x']=0; state['y']=0
            continue
        pos=(rx+state['x'],ry+state['y'])
        state['x']+=w
        state['sh']=max(state.get('sh',0),h)
        return pos

newg=[]
fail=0
for g in glyphs:
    idx,x,y,w,h,ox,oy,adv=g
    if w<=0 or h<=0 or x<0 or y<0:
        newg.append(g); continue
    scale=1.0
    nw=max(1,int(round(w*scale))); nh=max(1,int(round(h*scale)))
    sub=old_img.crop((1024+x,y,1024+x+w,y+h))
    sub=sub.filter(ImageFilter.MaxFilter(3))
    if (nw,nh)!=(w,h):
        sub=sub.resize((nw,nh),Image.LANCZOS)
    p=place(nw,nh)
    if p is None:
        # shrink everything remaining? just skip (should not happen)
        fail+=1; newg.append(g); continue
    canvas.paste(sub,p,sub)
    newg.append([idx,p[0],p[1],nw,nh,int(round(ox*scale)),int(round(oy*scale)),int(round(adv*scale))])
print("packed fail",fail)

# encode texture 70
data,_=image_to_texture2d(canvas,4,flip=True)
resS=os.path.join(OUT,"resources.assets.resS")
shutil.copy(os.path.join(SRC,"resources.assets.resS"), resS)
sz=os.path.getsize(resS); off=(sz+15)//16*16
with open(resS,"ab") as f: f.write(b"\0"*(off-sz)); f.write(data)
print("resS off",off,"size",len(data))
o70=sf.objects[70]; t=o70.read_typetree()
t.update(m_Name='Interface',m_Width=W,m_Height=H,m_CompleteImageSize=len(data),m_MipCount=1,m_IsReadable=False,m_ImageCount=1,m_TextureFormat=4,m_TextureDimension=2)
t['image data']=b''; t['m_StreamData']={'path':'resources.assets.resS','offset':off,'size':len(data)}
o70.save_typetree(t)

# font 1192 -> same material as interface, full-rect uv
raw=sf.objects[1192].get_raw_data()
out=bytearray(raw[:32])+struct.pack('<iq',0,2)+struct.pack('<4f',0,0,1,1)+struct.pack('<i',0)
out+=struct.pack('<3i',size,base,W)+struct.pack('<i',H)+struct.pack('<i',0)+struct.pack('<i',len(newg))
for g in newg: out+=struct.pack('<8i',*g)
out+=struct.pack('<2i',0,0)+struct.pack('<iq',0,0)+struct.pack('<iq',0,0)
sf.objects[1192].set_raw_data(bytes(out)); sf.mark_changed()
print("font bytes",len(out))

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
env.save(pack="none", out_path=OUT)
for f in ["level1","level2","sharedassets1.assets","sharedassets2.assets"]:
    pass
print("saved", os.path.getsize(os.path.join(OUT,"resources.assets")))
canvas.save(r"__WORKSPACE__\nf17_canvas.png")
