import UnityPy, collections, os
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\Resources\unity default resources"
env=UnityPy.load(p)
c=collections.Counter(); big=[]
for o in env.objects:
    c[o.type.name]+=1
    raw=o.get_raw_data()
    if len(raw)>200000: big.append((len(raw),o.type.name,o.path_id))
print(c)
print("big:",sorted(big,reverse=True)[:12])
