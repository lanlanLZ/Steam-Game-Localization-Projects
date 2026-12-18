import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
base=3849712
f=open(p,'rb'); f.seek(base); ln=struct.unpack('<I',f.read(8)[4:])[0]
cnt=struct.unpack('<I',f.read(4))[0]
print("TPAG len",ln,"count",cnt)
ptrs=struct.unpack(f'<{cnt}I', f.read(4*cnt))
for i,pp in enumerate(ptrs[:15]):
    f.seek(pp)
    b=f.read(40)
    print(i, "at",hex(pp), b.hex())
