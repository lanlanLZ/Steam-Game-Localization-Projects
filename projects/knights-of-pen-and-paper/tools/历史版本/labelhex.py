import os,struct
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
env=UnityPy.load(os.path.join(G,"level2"))
af=[f for f in env.files.values() if os.path.basename(f.name)=="level2"][0]
o=af.objects[3868]
d=o.get_raw_data()
print("len",len(d))
print(d[:96].hex(" "))
# find all 12-byte PPtr-like tuples
for off in range(0,min(len(d),200),4):
    fid=struct.unpack_from("<i",d,off)[0]
    pid=struct.unpack_from("<q",d,off+4)[0]
    if 0<=fid<10 and 0<pid<100000:
        print("off",off,"fid",fid,"pid",pid)
