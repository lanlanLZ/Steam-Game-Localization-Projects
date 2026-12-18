import os,struct
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
for f in ['resources.assets','sharedassets1.assets','sharedassets2.assets','level1','level2']:
    p=os.path.join(base,f)
    d=open(p,'rb').read()
    out={}
    for fid in range(0,8):
        for pid,name in [(1192,'font'),(1193,'stroke')]:
            b=struct.pack('<iq',fid,pid); n=d.count(b)
            if n: out[(fid,name)]=n
    print(f,out)
