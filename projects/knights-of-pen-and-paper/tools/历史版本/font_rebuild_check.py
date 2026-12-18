import struct, UnityPy
env=UnityPy.load(r"__WORKSPACE__\build\stage\resources.assets")
sf=env.file
raw=sf.objects[1192].get_raw_data()
print("raw len",len(raw))
hdr=raw[:32]
m,o=struct.unpack_from('<iq',raw,32),36
mat=struct.unpack_from('<iq',raw,32)
uv=struct.unpack_from('<4f',raw,44)
f=60
gcount=struct.unpack_from('<i',raw,f)[0]
size,base,w,h=struct.unpack_from('<4i',raw,f+4)
nl=struct.unpack_from('<i',raw,f+20)[0]
name=raw[f+24:f+24+nl].decode()
co=(f+24+nl+3)&~3
n=struct.unpack_from('<i',raw,co)[0]
gl=[struct.unpack_from('<8i',raw,co+4+32*i) for i in range(n)]
tail=co+4+32*n
sp=struct.unpack_from('<2i',raw,tail)
atl=struct.unpack_from('<iq',raw,tail+8)
rep=struct.unpack_from('<iq',raw,tail+20)
print("mat",mat,"uv",uv,"glyphs",gcount,n,"size",size,"base",base,w,h,"name",name)
print("spacing",sp,"atlas",atl,"rep",rep,"end",tail+32)
out=bytearray(hdr)
out+=struct.pack('<iq',*mat)
out+=struct.pack('<4f',*uv)
out+=struct.pack('<i',gcount)+struct.pack('<4i',size,base,w,h)
out+=struct.pack('<i',len(name))+name.encode()+b'\0'*(((len(name)+3)&~3)-len(name))
out+=struct.pack('<i',n)
for g in gl: out+=struct.pack('<8i',*g)
out+=struct.pack('<2i',*sp)+struct.pack('<iq',*atl)+struct.pack('<iq',*rep)
print("reemit identical:",bytes(out)==raw,len(out))
