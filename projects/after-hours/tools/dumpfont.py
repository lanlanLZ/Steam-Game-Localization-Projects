import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
base=3653632
f.seek(base); raw=f.read(140)
for i in range(0,len(raw),16):
    chunk=raw[i:i+16]
    hexs=' '.join(f'{b:02x}' for b in chunk)
    asc=''.join(chr(b) if 32<=b<127 else '.' for b in chunk)
    print(f"{base+i:>9} {hexs:<48} {asc}")
# glyph object sample
for off in (3654100, 3654116, 3654132):
    f.seek(off); b=f.read(16)
    print(off, b.hex(), struct.unpack('<IHHHHhh', b))
