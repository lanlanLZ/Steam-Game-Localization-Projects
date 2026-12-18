import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2274:
        raw=o.get_raw_data()
print("total",len(raw))
for k in range(12):
    off=84+k*32
    print(k,struct.unpack_from('<8i',raw,off))
print("last",[(off,struct.unpack_from('<8i',raw,off)) for off in range(len(raw)-32,len(raw),32)])
