import UnityPy
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2274:
        raw=o.get_raw_data()
best=[]
for phase in range(64,160):
    for stride in range(20,64):
        n=200
        a=raw[phase:phase+stride*n]
        b=raw[phase+stride:phase+stride*(n+1)]
        if len(b)<len(a): continue
        # compare first int of each record as likely index
        ok=0
        for k in range(0,n-1):
            v1=int.from_bytes(raw[phase+k*stride:phase+k*stride+4],'little',signed=True)
            v2=int.from_bytes(raw[phase+(k+1)*stride:phase+(k+1)*stride+4],'little',signed=True)
            if 0<=v1<70000 and 0<v2-v1<5: ok+=1
        if ok>100: best.append((ok,phase,stride))
best.sort(reverse=True)
print(best[:10])
