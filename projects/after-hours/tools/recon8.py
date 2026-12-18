import struct
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
def read(o,n):
    f.seek(o); return f.read(n)
def hexd(o,n):
    b=read(o,n); 
    for i in range(0,n,16):
        chunk=b[i:i+16]
        print(f"{o+i:08x}  {chunk.hex(' '):<48} {''.join(chr(c) if 32<=c<127 else '.' for c in chunk)}")
print("== TXTR struct area")
hexd(4405764,64)
print("== first png start")
hexd(4408320,48)
print("== TPAG chunk start")
hexd(3849712,80)
print("== font texptr target")
hexd(3866184,64)
