import UnityPy, struct
p=r"__WORKSPACE__\build\new\knightspp_Data\resources.assets"
env=UnityPy.load(p); sf=env.file
print("objects",len(sf.objects))
for pid in (900001,900002,1192):
    o=sf.objects[pid]
    print(pid, o.type.name, o.byte_size)
t=sf.objects[900001].read_typetree()
print({k:t[k] for k in ('m_Name','m_Width','m_Height','m_MipCount','m_CompleteImageSize','m_StreamData')})
print("imgdata",len(t['image data']))
mt=sf.objects[900002].read_typetree()
print("mat",mt['m_Name'],[x for x in mt['m_SavedProperties']['m_TexEnvs'] if x[0]=='_MainTex'])
img=sf.objects[900001].read().image
print("decoded",img.size)
img.save(r"__WORKSPACE__\check_font.png")
raw=sf.objects[1192].get_raw_data()
print("uifont len",len(raw))
size,base,w,h=struct.unpack_from('<4i',raw,60)
print("font",size,base,w,h)
# sample glyphs
co=60
nl=struct.unpack_from('<i',raw,co+20)[0]; g0=(co+24+nl+3)&~3
n=struct.unpack_from('<i',raw,g0)[0]; print("glyphs",n)
d={}
for i in range(n):
    g=struct.unpack_from('<8i',raw,g0+4+32*i); d[g[0]]=g
print("A",d.get(65),"的",d.get(0x7684),"中",d.get(0x4E2D))
