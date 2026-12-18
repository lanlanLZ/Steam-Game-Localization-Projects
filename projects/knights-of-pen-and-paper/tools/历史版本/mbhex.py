import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2274:
        raw=o.get_raw_data()
        i=raw.find(b'Munro')
        print("Munro at",i,"len",len(raw))
        # print ints around
        start=max(0,(i-40)//4*4)
        for off in range(0,200,4):
            print(off, struct.unpack_from('<i',raw,off)[0], raw[off:off+4].hex())
