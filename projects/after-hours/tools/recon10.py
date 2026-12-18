import struct
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
def read(o,n):
    f.seek(o); return f.read(n)
def u32(o): return struct.unpack('<I',read(o,4))[0]
F=3653632; fcnt=u32(F+8); ptrs=[u32(F+12+4*i) for i in range(fcnt)]
TPG=3865628
def is_item(v): return 3865628<=v<3865628+22*3976 and (v-3865628)%22==0
for i,pt in enumerate(ptrs):
    b=read(pt,84); words=struct.unpack('<21I',b)
    print(f"font{i} pt={pt}")
    for j,w in enumerate(words):
        tag=""
        if is_item(w): tag=f" <== TPAGITEM idx={(w-TPG)//22} {struct.unpack('<11H',read(w,22))}"
        print(f"   +{j*4:02d}: {w:10d} 0x{w:08x} {struct.unpack('<f',struct.pack('<I',w))[0]:.6g}{tag}")
    print()
