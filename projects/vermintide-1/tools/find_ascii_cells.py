import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image, ImageFont, ImageDraw
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
A = np.array(Image.open(p).convert("RGBA"))[...,3].astype(np.float32)/255.0

def cell(r,c):
    return A[r*36+1:(r+1)*36, c*36+1:(c+1)*36]

def norm(a, box=32):
    ys,xs = np.nonzero(a>0.2)
    if len(ys)==0: return None
    a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    h,w = a.shape
    s = box/max(h,w)
    img2 = Image.fromarray((a*255).astype(np.uint8)).resize((max(1,int(w*s)), max(1,int(h*s))), Image.LANCZOS)
    out = np.zeros((box,box), np.float32)
    b = np.array(img2).astype(np.float32)/255.0
    y0=(box-b.shape[0])//2; x0=(box-b.shape[1])//2
    out[y0:y0+b.shape[0], x0:x0+b.shape[1]] = b
    return out

def render(ch, size=34):
    f = ImageFont.truetype(r"__LOCAL_PATH__", size)
    img = Image.new("L", (56,56), 0)
    ImageDraw.Draw(img).text((28,28), ch, font=f, fill=255, anchor="mm")
    return norm(np.array(img).astype(np.float32)/255.0)

def score(a,b):
    a=a/(np.linalg.norm(a)+1e-6); b=b/(np.linalg.norm(b)+1e-6)
    return float((a*b).sum())

for ch in ["A","a","0","!","Ｚ","Α"]:
    ref = render(ch)
    best = []
    for r in range(28, 48):
        for c in range(190):
            a = norm(cell(r,c))
            if a is None: continue
            s = score(a, ref)
            best.append((s, r, c))
    best.sort(reverse=True)
    print(ch, [(round(s,3), r, c, hex(0x81+r), hex(0x40+c if c<63 else 0x80+c-63)) for s,r,c in best[:3]])
