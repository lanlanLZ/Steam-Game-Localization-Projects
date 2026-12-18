import struct,json
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
d=open(p,'rb').read(4600000)
def u32(o): return struct.unpack_from('<I',d,o)[0]
def u16(o): return struct.unpack_from('<H',d,o)[0]
def s(o,maxtry=3):
    for cand in (o,):
        ln=u32(cand)
        if 0 < ln < 300 and cand+4+ln <= len(d):
            raw=d[cand+4:cand+4+ln]
            try:
                t=raw.decode('utf8')
                if all(31 < ord(c) < 0x3000 for c in t): return t
            except: pass
    return None
F=3653632; fcnt=u32(F+8)
ptrs=[u32(F+12+4*i) for i in range(fcnt)]
out=[]
TP=3849712
def tpag(i):
    o=TP+12+26*i
    return dict(x=u16(o),y=u16(o+2),w=u16(o+4),h=u16(o+6),tx=u16(o+8),ty=u16(o+10),tw=u16(o+12),th=u16(o+14),bw=u16(o+16),bh=u16(o+18),tex=u16(o+20))
for i,pt in enumerate(ptrs):
    np_=u32(pt); dp=u32(pt+4)
    em=u32(pt+8); bold=u32(pt+12); ital=u32(pt+16)
    rs=u16(pt+20); cs=d[pt+22]; aa=d[pt+23]; re=u32(pt+24); texptr=u32(pt+28)
    sx,sy=struct.unpack_from('<ff',d,pt+32); gc=u32(pt+40)
    name=s(np_); disp=s(dp)
    g=[]
    for k in range(gc):
        gp=u32(pt+44+4*k)
        if gp+16>len(d): break
        ch=u16(gp);x=u16(gp+2);y=u16(gp+4);w=u16(gp+6);h=u16(gp+8)
        sh=struct.unpack_from('<h',d,gp+10)[0]; off=struct.unpack_from('<h',d,gp+12)[0]
        g.append((ch,x,y,w,h,sh,off))
    t=tpag(texptr) if texptr else None
    out.append(dict(i=i,pt=pt,name=name,disp=disp,em=em,rs=rs,cs=cs,aa=aa,re=re,texptr=texptr,sx=sx,sy=sy,gc=gc,glyphs=g,texitem=t))
json.dump(out,open('fonts.json','w'),ensure_ascii=False,indent=1)
print("names:",[ (f['i'],f['name'],f['disp'],f['em'],f['gc'],f['texitem']) for f in out])
