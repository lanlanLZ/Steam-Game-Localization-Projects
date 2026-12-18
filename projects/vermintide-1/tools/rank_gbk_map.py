import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image, ImageFont, ImageDraw
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
im = Image.open(p).convert("RGBA")
A = np.array(im)[...,3].astype(np.float32)/255.0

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

def render(ch, fp=r"__LOCAL_PATH__", size=34):
    f = ImageFont.truetype(fp, size)
    img = Image.new("L", (56,56), 0)
    ImageDraw.Draw(img).text((28,28), ch, font=f, fill=255, anchor="mm")
    return norm(np.array(img).astype(np.float32)/255.0)

def score(a,b):
    a=a/(np.linalg.norm(a)+1e-6); b=b/(np.linalg.norm(b)+1e-6)
    return float((a*b).sum())

def gbk_pos(ch):
    b = ch.encode('gbk'); lead, trail = b[0], b[1]
    return lead-0x81, ((trail-0x40) if trail < 0x7F else (trail-0x80+63))

import random
random.seed(1)
pool = [chr(cp) for cp in range(0x4E00, 0x9FA6)]
tests = "社鼠疫中文字体测试末战争战锤矮人精灵法师猎巫人"
ranks = []
for ch in tests:
    r,c = gbk_pos(ch)
    a = norm(cell(r,c))
    cands = [ch] + random.sample(pool, 30)
    sc = sorted(((score(a, render(x)), x) for x in cands), reverse=True)
    rank = [x for _,x in sc].index(ch) + 1
    ranks.append(rank)
    print(f"{ch}: cell=({r},{c}) top3={[(round(s,2),x) for s,x in sc[:3]]} rank={rank}")
print("mean rank:", sum(ranks)/len(ranks), "of 31")
