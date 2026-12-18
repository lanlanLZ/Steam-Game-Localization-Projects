import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2274: raw=o.get_raw_data()
recs={}
for k in range((len(raw)-84-24)//32):
    r=struct.unpack_from('<8i',raw,84+k*32)
    recs[r[0]]=r
for c in (32,33,65,72,72,97,0x4E2D,0x7684,0x6210,0x4F60):
    print(hex(c),recs.get(c))
