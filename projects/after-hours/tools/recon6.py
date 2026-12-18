import struct,json,zlib
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
def read(o,n):
    f.seek(o); return f.read(n)
def u32b(b,o): return struct.unpack_from('<I',b,o)[0]
# TXTR chunk header
f.seek(4404480); hdr=read(4404480,16); print("TXTR hdr",hdr)
cnt=u32b(hdr,8); print("tex count",cnt)
# entries: guess 8 bytes each (scaled u32, ptr u32) then ptr table? print first 40 bytes
print(read(4404492,40).hex())
