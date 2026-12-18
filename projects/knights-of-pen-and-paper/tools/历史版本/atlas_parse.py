import UnityPy,struct
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
o=[x for x in env.objects if x.path_id==1190][0]
raw=o.get_raw_data()
o1=32; nl=struct.unpack_from('<i',raw,28)[0]; o1=32+nl; o1=(o1+3)//4*4
print("material",struct.unpack_from('<iq',raw,o1)); o1+=12
cnt=struct.unpack_from('<i',raw,o1)[0]; o1+=4
print("sprites",cnt)
sp=[]
for k in range(cnt):
    l=struct.unpack_from('<i',raw,o1)[0]; o1+=4
    name=raw[o1:o1+l].decode('utf8','replace'); o1+=l; o1=(o1+3)//4*4
    outer=struct.unpack_from('<4f',raw,o1); o1+=16
    inner=struct.unpack_from('<4f',raw,o1); o1+=16
    pad=struct.unpack_from('<4f',raw,o1); o1+=16
    sp.append((name,outer,inner,pad))
print("end",o1,"of",len(raw))
for name,outer,inner,pad in sp:
    if name in ('Munro','munroStroke','icon-twitter','enemy_shadow'):
        print(name,"outer",outer,"inner",inner,"pad",pad)
xs=[outer for _,outer,_,_ in sp]
print("max x+w", max(o[0]+o[2] for o in xs), "max y+h", max(o[1]+o[3] for o in xs))
