import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2274:
        raw=o.get_raw_data()
recs=[struct.unpack_from('<8i',raw,84+k*32) for k in range((len(raw)-84-24)//32)]
print("n",len(recs))
codes=[r[0] for r in recs]
print("mincode",min(codes),"maxcode",max(codes),"uniq",len(set(codes)))
print("first10",recs[:3])
xs=[r[1] for r in recs]; ys=[r[2] for r in recs]
print("x range",min(xs),max(xs),"y range",min(ys),max(ys))
print("x>1024",sum(1 for v in xs if v>1024))
import collections
print("x hist",collections.Counter(v//256 for v in xs))
print("y hist",collections.Counter(v//512 for v in ys))
print("trailer",raw[-24:].hex())
