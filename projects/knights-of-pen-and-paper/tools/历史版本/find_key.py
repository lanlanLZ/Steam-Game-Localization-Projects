import os,glob
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
pats=[b"System_Audio",b"Menu_Settings_Button",b"System_Music",b"System_Language"]
for p in sorted(glob.glob(os.path.join(G,"*.assets")))+sorted(glob.glob(os.path.join(G,"level*")))+[os.path.join(G,"globalgamemanagers")]:
    if not os.path.isfile(p): continue
    d=open(p,"rb").read()
    hits=[(pat,d.find(pat)) for pat in pats if d.find(pat)>=0]
    if hits: print(os.path.basename(p),hits)
