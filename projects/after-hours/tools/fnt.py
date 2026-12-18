import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
d = open(p,'rb').read()
base=3653632; ln=struct.unpack('<I', d[base+4:base+8])[0]
cnt=struct.unpack('<I', d[base+8:base+12])[0]
ptrs=struct.unpack_from(f'<{cnt}I', d, base+12)
print("FONT block len",ln,"count",cnt,"ptrs",[hex(x) for x in ptrs])
def u32(o): return struct.unpack_from('<I', d, o)[0]
for k,pp in enumerate(ptrs):
    found=None
    for off in range(pp, pp+160, 4):
        n=u32(off)
        if 1<=n<=3000 and off+4+4*n < len(d):
            try:
                g0=u32(off+4)
                if not (base<=g0<base+ln+4000): continue
                chars=[struct.unpack_from('<H', d, u32(off+4+4*i))[0] for i in range(min(n,4))]
                if chars==sorted(chars) and chars[0]<200:
                    found=(off,n,g0,chars); break
            except Exception: pass
    if found:
        off,n,g0,chars=found
        ch=[struct.unpack_from('<H', d, u32(off+4+4*i))[0] for i in range(n)]
        print(f"font{k}: ptr={hex(pp)} countoff={hex(off)} glyphs={n} first={ch[:6]} last={ch[-3:]} asc={ch==sorted(ch)}")
    else:
        print(f"font{k}: ptr={hex(pp)} unresolved raw={d[pp:pp+60].hex()}")
