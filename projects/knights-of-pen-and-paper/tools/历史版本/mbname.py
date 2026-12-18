import UnityPy, struct, sys
def parse(raw):
    off=0
    go=struct.unpack_from('<ii',raw,off); off+=8
    en=raw[off]; off+=1
    off=(off+3)&~3
    sc=struct.unpack_from('<ii',raw,off); off+=8
    ln=struct.unpack_from('<i',raw,off)[0]; off+=4
    name=raw[off:off+ln].decode('utf8','replace'); off+=ln
    off=(off+3)&~3
    return go,en,sc,name,off
p=sys.argv[1]
env=UnityPy.load(p)
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    try:
        go,en,sc,name,off=parse(raw)
        if o.path_id==int(sys.argv[2]) or 'Munro' in name:
            print(o.path_id,len(raw),go,en,sc,repr(name),"fields_off",off)
            print(raw[off:off+80].hex())
    except Exception as e:
        pass
