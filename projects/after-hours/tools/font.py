import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
base = 3653632
f=open(p,'rb'); f.seek(base); hdr=f.read(8); ln=struct.unpack('<I',hdr[4:])[0]
cnt=struct.unpack('<I',f.read(4))[0]
print("FONT len",ln,"count",cnt)
start=base+12
# find readable font names near start
blob=f.read(200)
print(blob.hex())
print("ascii:", ''.join(chr(c) if 32<=c<127 else '.' for c in blob))
