import struct
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\level2"
d=open(base,'rb').read()
for pid,name in [(1193,'stroke'),(1192,'font')]:
    b=struct.pack('<iq',0,pid)
    start=0
    while True:
        i=d.find(b,start)
        if i<0: break
        start=i+1
        off=i+12
        try:
            l=struct.unpack_from('<i',d,off)[0]
            s=d[off+4:off+4+l]
            if 0<l<200:
                print(name,i,repr(s.decode('utf8','replace')))
            else:
                print(name,i,"len",l)
        except Exception as e: print(name,i,e)
