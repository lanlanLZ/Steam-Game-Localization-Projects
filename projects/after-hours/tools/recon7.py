import struct,json
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
def read(o,n):
    f.seek(o); return f.read(n)
def u32(o): return struct.unpack('<I',read(o,4))[0]
def u16(o): return struct.unpack('<H',read(o,2))[0]
# TXTR
T=4404480; tcnt=u32(T+8)
structs=T+12+4*tcnt
info=[]
for i in range(tcnt):
    st=structs+8*i
    scaled=u32(st); bp=u32(st+4)
    ln=u32(bp)
    ihdr=read(bp+4+16,13)
    w,h=struct.unpack('>II',ihdr[:8]); bd=ihdr[8]; ct=ihdr[9]
    info.append(dict(i=i,scaled=scaled,blob=bp,len=ln,w=w,h=h,bd=bd,ct=ct))
json.dump(info,open('textures.json','w'))
for i in (0,2,7):
    print("tex",i,info[i])
# TPAG items per tex
TP=3849712; tpcnt=u32(TP+8); TPD=TP+12
pertex={}
for k in range(tpcnt):
    o=TPD+26*k
    x=u16(o);y=u16(o+2);w=u16(o+4);h=u16(o+6);tex=u16(o+20)
    pertex.setdefault(tex,[]).append((x,y,w,h,k))
print("ttex groups sizes:",{k:len(v) for k,v in sorted(pertex.items())})
for i in (0,2,7):
    items=pertex.get(i,[])
    occ=bytearray(2048*2048//64)  # 8x8 blocks
    for (x,y,w,h,k) in items:
        for yy in range(y//8,(y+h+7)//8):
            row=yy*256
            for xx in range(x//8,(x+w+7)//8):
                if 0<=row+xx<len(occ): occ[row+xx]=1
    free=occ.count(0)
    print(f"tex{i}: items={len(items)} free8x8blocks={free} ({free*64} px = {free*64/(2048*2048)*100:.1f}%)")
    # largest free rect search coarse
    best=(0,0,0,0,0)
    import sys
    W=256
    for yy in range(0,W):
        run=0
        for xx in range(0,W):
            if occ[yy*W+xx]==0: run+=1
            else:
                if run>best[2]: best=(xx-run,yy,run,1,run*64)
                run=0
        if run>best[2]: best=(W-run,yy,run,1,run*64)
    print("  best single run",best)
