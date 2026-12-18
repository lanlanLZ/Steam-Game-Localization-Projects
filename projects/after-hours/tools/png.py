import re, os
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
sig=b'\x89PNG\r\n\x1a\n'
data=f.read()
print("file size", len(data))
pos=[]; i=0
while True:
    j=data.find(sig,i)
    if j<0: break
    pos.append(j); i=j+1
print("png count", len(pos))
# extract sizes via IHDR: after sig, IHDR length(4)+'IHDR'+w(4)+h(4)
import struct
sizes=[]
for j in pos:
    w,h=struct.unpack('>II', data[j+16:j+24])
    sizes.append((w,h))
from collections import Counter
print("dims top:", Counter(sizes).most_common(8))
# dump a few of the biggest
big=sorted(zip(pos,sizes), key=lambda t:-(t[1][0]*t[1][1]))[:6]
for k,(j,(w,h)) in enumerate(big):
    end=data.find(b'IEND', j)
    blob=data[j:end+8]
    fn=f"tex/big{k}_{w}x{h}.png"
    open(fn,'wb').write(blob)
    print(fn, len(blob))
