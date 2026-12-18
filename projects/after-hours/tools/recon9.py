import struct
p=r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
def read(o,n):
    f.seek(o); return f.read(n)
def u16(b,o): return struct.unpack_from('<H',b,o)[0]
TPG=3865628
b=read(TPG,22*8)
for i in range(8):
    it=b[i*22:(i+1)*22]
    vals=struct.unpack('<11H',it)
    print(i,TPG+i*22,vals)
# scan for big items
big=[]
for i in range(3976):
    o=TPG+22*i
    b2=read(o,22)
    x,y,w,h,tx,ty,tw,th,bw,bh,tex=struct.unpack('<11H',b2)
    if w>=512 or h>=512:
        big.append((i,o,x,y,w,h,tx,ty,tw,th,bw,bh,tex))
print("big items:",len(big))
for r in big[:40]: print(r)
