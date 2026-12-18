import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image, ImageFont, ImageDraw
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
im = Image.open(p).convert("RGBA")
A = np.array(im)[...,3].astype(np.float32)/255.0

def cell(r,c):
    return A[r*36+1:(r+1)*36, c*36+1:(c+1)*36]

def render(ch, fontpath, size=34):
    f = ImageFont.truetype(fontpath, size)
    img = Image.new("L", (48,48), 0)
    d = ImageDraw.Draw(img)
    d.text((24,24), ch, font=f, fill=255, anchor="mm")
    a = np.array(img).astype(np.float32)/255.0
    ys, xs = np.nonzero(a > 0.2)
    if len(ys)==0: return None
    a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    # resize to fit 32x32 box preserving aspect
    h,w = a.shape
    s = 32/max(h,w)
    img2 = Image.fromarray((a*255).astype(np.uint8)).resize((max(1,int(w*s)), max(1,int(h*s))), Image.LANCZOS)
    out = np.zeros((32,32), np.float32)
    b = np.array(img2).astype(np.float32)/255.0
    y0=(32-b.shape[0])//2; x0=(32-b.shape[1])//2
    out[y0:y0+b.shape[0], x0:x0+b.shape[1]] = b
    return out

def norm(a):
    ys,xs = np.nonzero(a>0.2)
    if len(ys)==0: return None
    a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    h,w = a.shape
    s = 32/max(h,w)
    img2 = Image.fromarray((a*255).astype(np.uint8)).resize((max(1,int(w*s)), max(1,int(h*s))), Image.LANCZOS)
    out = np.zeros((32,32), np.float32)
    b = np.array(img2).astype(np.float32)/255.0
    y0=(32-b.shape[0])//2; x0=(32-b.shape[1])//2
    out[y0:y0+b.shape[0], x0:x0+b.shape[1]] = b
    return out

fonts = [r"__LOCAL_PATH__", r"__LOCAL_PATH__", r"__LOCAL_PATH__", r"__LOCAL_PATH__"]
cands = [chr(cp) for cp in range(0x4E00, 0x4E40)]
refs = {}
for fp in fonts:
    for ch in cands:
        r = render(ch, fp)
        if r is not None: refs[(fp,ch)] = r

def score(a,b):
    a=a/(np.linalg.norm(a)+1e-6); b=b/(np.linalg.norm(b)+1e-6)
    return float((a*b).sum())

for c in range(8):
    a = norm(cell(0,c))
    best = []
    for (fp,ch), r in refs.items():
        best.append((score(a,r), ch, fp.split('\\')[-1]))
    best.sort(reverse=True)
    print(f"cell(0,{c}):", [(round(s,3), ch, f) for s,ch,f in best[:3]])
