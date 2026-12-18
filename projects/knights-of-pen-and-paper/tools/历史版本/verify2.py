import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
env=UnityPy.load(r"__WORKSPACE__\build\new2\level2"); sf=next(iter(env.files.values()))
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8','replace'); o=(o+n+3)&~3
    return s,o
for pid in (3550,3867,3195):
    r=sf.objects[pid].get_raw_data()
    font=struct.unpack_from('<iq',r,68)
    txt,_=rstr(r,80)
    print(pid,"font",font,"text",repr(txt))
env2=UnityPy.load(r"__WORKSPACE__\build\new2\resources.assets"); sf2=env2.file
print("objs",len(sf2.objects),"has 900004",900004 in sf2.objects,"has 900001",900001 in sf2.objects)
for pid,o in sf2.objects.items():
    if o.type.name=='TextAsset':
        t=o.read_typetree()
        if t['m_Name']=='EN_Interface':
            print("EN_Interface len",len(t['m_Script']),"音乐测试" in t['m_Script'])
