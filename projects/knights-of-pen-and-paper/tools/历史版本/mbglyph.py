import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2274:
        raw=o.get_raw_data()
for base in (96,100,104,108):
    print("=== glyph start",base)
    for k in range(6):
        off=base+k*32
        print(k,struct.unpack_from('<8i',raw,off))
