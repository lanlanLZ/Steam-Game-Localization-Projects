import struct
d=open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
blob=0x777cc; n=28
# expected offsets
pos=blob; offs=[]
for i in range(n):
    offs.append(pos-blob)
    pos=d.find(b"\x00",pos)+1
print("string offsets",[hex(x) for x in offs[:8]])
start=blob-8*n
print("index start",hex(start))
for i in range(6):
    h,o=struct.unpack_from("<II",d,start+i*8)
    print(i,hex(h),hex(o),"match" if o in offs else "NO")
