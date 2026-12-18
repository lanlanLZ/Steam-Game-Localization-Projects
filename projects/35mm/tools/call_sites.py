import sys
import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase

DLL = sys.argv[1]
NAMES = set(sys.argv[2].split(","))

class BufReader(CilMethodBodyReaderBase):
    def __init__(self, buf): self.buf=buf; self.off=0
    def read(self,n):
        b=self.buf[self.off:self.off+n]; self.off+=len(b); return b
    def tell(self): return self.off
    def seek(self,o): self.off=o; return o

pe=dnfile.dnPE(DLL)
mdt=pe.net.mdtables
tds=mdt.TypeDef.rows; methods=mdt.MethodDef.rows
# owner map
starts=[]
for i,td in enumerate(tds):
    if td.MethodList: starts.append((td.MethodList[0].row_index, i))
starts.sort()
owner={}
for k,(s,i) in enumerate(starts):
    e = starts[k+1][0] if k+1 < len(starts) else len(methods)+1
    for t in range(s,e): owner[t]=str(tds[i].TypeName)

# target method tokens by name (MethodDef table)
targets={}
for mi,m in enumerate(methods):
    if str(m.Name) in NAMES:
        targets[0x06000000 | (mi+1)] = "%s::%s" % (owner.get(mi+1,"?"), m.Name)
print("targets:", {hex(k):v for k,v in targets.items()})
hits={}
for mi,m in enumerate(methods):
    if not m.Rva: continue
    try:
        data=pe.get_data(m.Rva, 0x4000)
        if not data: continue
        body=CilMethodBody(BufReader(data))
    except Exception:
        continue
    for ins in body.instructions:
        o=ins.operand
        if o is not None and getattr(o,"table",None)==0x06 and o.value in targets:
            key="%s::%s" % (owner.get(mi+1,"?"), m.Name)
            hits.setdefault(key,[]).append((ins.offset, targets[o.value]))
for k,v in hits.items():
    print("CALLER", k)
    for off,nm in v: print("   IL_%04x -> %s" % (off,nm))
