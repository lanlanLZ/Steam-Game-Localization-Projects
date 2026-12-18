import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\level2"
env=UnityPy.load(p); sf=env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
for pid in (3867,557):
    o=sf.objects.get(pid)
    if not o: print(pid,"missing"); continue
    raw=o.get_raw_data()
    print("pid",pid,"len",len(raw))
    for i in range(0,min(len(raw),120),4):
        print(" %3d %s  %r"%(i,raw[i:i+4].hex(),raw[i:i+4]))
