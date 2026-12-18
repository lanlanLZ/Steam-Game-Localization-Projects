import struct, UnityPy, os
GAME=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
OUT=r"__WORKSPACE__\build\fix_level2"; os.makedirs(OUT,exist_ok=True)
env=UnityPy.load(os.path.join(GAME,"level2")); sf=next(iter(env.files.values()))
def settext(raw,txt):
    n=struct.unpack_from('<i',raw,80)[0]
    end=(84+n+3)&~3
    tail=raw[end:]
    b=txt.encode()
    out=bytes(raw[:80])+struct.pack('<i',len(b))+b
    out+=b'\0'*((4-len(out)%4)%4)
    return bytearray(out+tail)
targets={3550:"System",3195:"AUDIO",3867:"MUSIC\n"}
for pid,txt in targets.items():
    raw=bytearray(sf.objects[pid].get_raw_data())
    if pid==3867: struct.pack_into('<q',raw,72,1192)
    new=settext(raw,txt)
    sf.objects[pid].set_raw_data(bytes(new))
    print(pid,len(raw),"->",len(new))
sf.mark_changed(); env.save(pack="none",out_path=OUT)
print("size",os.path.getsize(os.path.join(OUT,"level2")),"orig 571916")
