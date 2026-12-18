import UnityPy, struct, os, json
d=open(r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets","rb").read()
env=UnityPy.load(r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets")
def rd_str(d,p):
    n=struct.unpack_from('<i',d,p)[0]; p+=4
    if n<0 or n>1000: return None,p,("bad strlen",n)
    s=d[p:p+n].decode('utf-8','replace'); p+=n
    p=(p+3)&~3
    return s,p,None
def rd_bytes(d,p):
    n=struct.unpack_from('<i',d,p)[0]; p+=4
    if n<0 or p+n>len(d): return None,p,("bad len",n)
    b=d[p:p+n]; p+=n; p=(p+3)&~3
    return b,p,None
rows=[]
for o in env.objects:
    if o.type.name!='TextAsset': continue
    d0=o.get_raw_data()
    # try skip leading 2 bytes? inspect
    got=None
    for skip in (0,2,4):
        p=skip
        name,p,e1=rd_str(d0,p)
        if e1: continue
        data,p,e2=rd_bytes(d0,p)
        if e2: continue
        if p<=len(d0)+4 and name and all(c.isprintable() or c in '_-.' for c in name):
            got=(skip,name,data); break
    if got:
        rows.append((o.path_id,got[1],len(got[2]) if got[2] else 0,got[2][:40]))
    else:
        rows.append((o.path_id,'<<FAIL>>',len(d0),d0[:24]))
print(len(rows))
for r in sorted(rows,key=lambda x:x[1]):
    print(r[0], r[1][:40], r[2], repr(r[3][:30]) if isinstance(r[3],bytes) else r[3])
