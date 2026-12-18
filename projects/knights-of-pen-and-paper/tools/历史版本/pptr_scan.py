import os,struct
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
def pat(fid,pid): return struct.pack('<iq',fid,pid)
targets={ 'font1192':(0,1192),'stroke1193':(0,1193),'atlas1190':(0,1190) }
for f in ['resources.assets','sharedassets1.assets','sharedassets2.assets','sharedassets3.assets','level0','level1','level2']:
    p=os.path.join(base,f)
    if not os.path.exists(p): continue
    d=open(p,'rb').read()
    res={}
    for name,(fid,pid) in targets.items():
        b=pat(fid,pid); n=d.count(b)
        res[name]=n
    print(f,res)
