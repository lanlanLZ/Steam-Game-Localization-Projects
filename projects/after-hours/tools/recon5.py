import struct,json
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
d=open(p,'rb').read(4600000)
def u32(o): return struct.unpack_from('<I',d,o)[0]
def u16(o): return struct.unpack_from('<H',d,o)[0]
TPD=3849724
def tpag(o):
    return dict(x=u16(o),y=u16(o+2),w=u16(o+4),h=u16(o+6),tx=u16(o+8),ty=u16(o+10),tw=u16(o+12),th=u16(o+14),bw=u16(o+16),bh=u16(o+18),tex=u16(o+20),idx=(o-TPD)//26,rem=(o-TPD)%26)
F=3653632; fcnt=u32(F+8)
ptrs=[u32(F+12+4*i) for i in range(fcnt)]
info=[]
for i,pt in enumerate(ptrs):
    np_=u32(pt); dp=u32(pt+4)
    em=u32(pt+8)
    rs=u16(pt+20); cs=d[pt+22]; aa=d[pt+23]; re=u32(pt+24); texptr=u32(pt+28)
    sx,sy=struct.unpack_from('<ff',d,pt+32); gc=u32(pt+40)
    g=[]
    for k in range(gc):
        gp=u32(pt+44+4*k)
        ch=u16(gp);x=u16(gp+2);y=u16(gp+4);w=u16(gp+6);h=u16(gp+8)
        sh=struct.unpack_from('<h',d,gp+10)[0]; off=struct.unpack_from('<h',d,gp+12)[0]
        g.append([ch,x,y,w,h,sh,off])
    info.append(dict(i=i,pt=pt,np=np_,dp=dp,em=em,rs=rs,cs=cs,aa=aa,re=re,texptr=texptr,sx=sx,sy=sy,gc=gc,glyphs=g,texitem=tpag(texptr) if 3849724<=texptr<3953100 else None))
json.dump(info,open('fonts.json','w'),ensure_ascii=False)
for f in info:
    t=f['texitem']
    print(f"font{f['i']} pt={f['pt']} np={f['np']} em={f['em']} gc={f['gc']} rs={f['rs']} re={f['re']} cs={f['cs']} aa={f['aa']} scale={f['sx']},{f['sy']}")
    print(f"   texitem={t}")
    print(f"   glyphs ch[{f['glyphs'][0][0]}..{f['glyphs'][-1][0]}] sample {f['glyphs'][:3]} {f['glyphs'][58:62]}")
print("bytes at name0:", d[info[0]['np']:info[0]['np']+40])
print("bytes at disp0:", d[info[0]['dp']:info[0]['dp']+40])
