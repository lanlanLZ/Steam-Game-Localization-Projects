import struct
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
d=open(p,'rb').read(4600000)
def u32(o): return struct.unpack_from('<I',d,o)[0]
def u16(o): return struct.unpack_from('<H',d,o)[0]
def s(o):
    ln=u32(o); return d[o+4:o+4+ln].decode('utf8','replace')
F=3653632; fcnt=u32(F+8)
ptrs=[u32(F+12+4*i) for i in range(fcnt)]
TP=3849712; tcnt=u32(TP+8)
def tpag(i):
    o=TP+12+26*i
    return dict(o=o,x=u16(o),y=u16(o+2),w=u16(o+4),h=u16(o+6),
                tx=u16(o+8),ty=u16(o+10),tw=u16(o+12),th=u16(o+14),bw=u16(o+16),bh=u16(o+18),tex=u16(o+20),extra=d[o+22:o+26].hex())
for i,pt in enumerate(ptrs):
    name=s(u32(pt)); disp=s(u32(pt+4)); em=u32(pt+8)
    rs=u16(pt+24); cs=d[pt+26]; aa=d[pt+27]; re=u32(pt+28); texptr=u32(pt+32)
    gx=struct.unpack_from('<ff',d,pt+36); gc=u32(pt+44)
    print(f"font{i} {name!r} disp={disp!r} em={em} rs={rs} charset={cs} aa={aa} re={re} glyphs={gc} texptr={texptr}")
    # glyph stats
    ws=[];hs=[];shifts=[]
    for k in range(min(gc,8)):
        gp=u32(pt+48+4*k)
        ch=u16(gp);x=u16(gp+2);y=u16(gp+4);w=u16(gp+6);h=u16(gp+8);sh=struct.unpack_from('<h',d,gp+10)[0];off=struct.unpack_from('<h',d,gp+12)[0]
        print(f"   g{k} ch={ch}({chr(ch) if 32<=ch<127 else '?'}) x={x} y={y} w={w} h={h} shift={sh} off={off}")
    for k in range(gc):
        gp=u32(pt+48+4*k); ws.append(u16(gp+6)); hs.append(u16(gp+8)); shifts.append(struct.unpack_from('<h',d,gp+10)[0])
    print(f"   wrange={min(ws)}-{max(ws)} hrange={min(hs)}-{max(hs)} shift={min(shifts)}-{max(shifts)}")
    if texptr:
        t=tpag(texptr)
        print(f"   texitem {t}")
