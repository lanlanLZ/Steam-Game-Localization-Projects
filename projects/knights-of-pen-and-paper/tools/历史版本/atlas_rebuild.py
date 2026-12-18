import struct, UnityPy
env=UnityPy.load(r"__WORKSPACE__\build\stage\resources.assets")
sf=env.file
o=sf.objects[1190]
raw=o.get_raw_data()
print("len",len(raw))
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8'); o=(o+n+3)&~3
    return s,o
def wstr(s):
    b=s.encode('utf8'); 
    out=struct.pack('<i',len(b))+b
    return out+b'\0'*(((len(b)+3)&~3)-len(b))
hdr=raw[:32]
o2=32
mat=struct.unpack_from('<iq',raw,o2); o2+=12
cnt=struct.unpack_from('<i',raw,o2)[0]; o2+=4
sprites=[]
for i in range(cnt):
    nm,o2=rstr(raw,o2)
    outer=struct.unpack_from('<4f',raw,o2); o2+=16
    inner=struct.unpack_from('<4f',raw,o2); o2+=16
    pad=struct.unpack_from('<4f',raw,o2); o2+=16
    sprites.append((nm,outer,inner,pad))
coord=struct.unpack_from('<i',raw,o2)[0]; o2+=4
ps=struct.unpack_from('<f',raw,o2)[0]; o2+=4
rep=struct.unpack_from('<iq',raw,o2); o2+=12
print("mat",mat,"sprites",cnt,"coord",coord,"pixelSize",ps,"rep",rep,"end",o2)
print("sample sprite", sprites[0][0], sprites[0][1])
# re-emit
out=bytearray(hdr)
out+=struct.pack('<iq',*mat)
out+=struct.pack('<i',cnt)
for nm,outer,inner,pad in sprites:
    out+=wstr(nm); out+=struct.pack('<4f',*outer); out+=struct.pack('<4f',*inner); out+=struct.pack('<4f',*pad)
out+=struct.pack('<i',coord)+struct.pack('<f',ps)+struct.pack('<iq',*rep)
print("reemit match", bytes(out)==raw, len(out))
