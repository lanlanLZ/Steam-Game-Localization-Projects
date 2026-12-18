import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
def load(f):
    env=UnityPy.load(base+"\\"+f)
    return env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
for f,pid in (("level1",557),("level2",3867),("level2",3195)):
    sf=load(f); raw=sf.objects[pid].get_raw_data()
    print("==",f,pid,"len",len(raw))
    for i in range(0,len(raw),4):
        print("  %3d %s"%(i,raw[i:i+4].hex()),end="")
        if (i//4)%6==5: print()
    print()
