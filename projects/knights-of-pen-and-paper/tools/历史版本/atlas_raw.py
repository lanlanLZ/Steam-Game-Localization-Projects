import UnityPy,struct
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
o=[x for x in env.objects if x.path_id==1190][0]
raw=o.get_raw_data()
i=raw.find(b'Munro'); print("Munro at",i)
print(raw[:32].hex(' '))
# material pptr after name
nl=struct.unpack_from('<i',raw,28)[0]
print("name len",nl, raw[32:32+nl])
o2=32+nl; o2=(o2+3)//4*4
mat=struct.unpack_from('<iq',raw,o2); print("material",mat)
o3=o2+12
cnt=struct.unpack_from('<i',raw,o3)[0]; print("sprite count",cnt,"at",o3)
def dump(i):
    print(raw[i-9:i+80].hex(' '))
for k in range(3):
    print("=== Munro window",i-60,i+120); print(raw[i-60:i+120])
