import sys
import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase

DLL = sys.argv[1]
SET_MEMBERS = {}
class BufReader(CilMethodBodyReaderBase):
    def __init__(self, buf): self.buf=buf; self.off=0
    def read(self,n):
        b=self.buf[self.off:self.off+n]; self.off+=len(b); return b
    def tell(self): return self.off
    def seek(self,o): self.off=o; return o

pe=dnfile.dnPE(DLL)
mdt=pe.net.mdtables
tds=mdt.TypeDef.rows
methods=mdt.MethodDef.rows
mrefs=mdt.MemberRef.rows

def clsname(coded):
    try:
        row=coded.row
        tn=getattr(row,"TypeName",None)
        if tn is not None: return str(tn)
    except Exception: pass
    return "?"

# find MemberRef tokens named set_fontSize / get_fontSize
wanted={}
for i,r in enumerate(mrefs):
    n=str(r.Name)
    if n in ("set_fontSize","get_fontSize"):
        wanted[0x0A000000 | (i+1)] = clsname(r.Class)+"::"+n
print("wanted tokens:", {hex(k):v for k,v in wanted.items()})

# build typedef ranges / method ownership
mowner={}
for ti,td in enumerate(tds):
    ms=td.MethodList[0].row_index if td.MethodList else 0
    me=tds[ti+1].MethodList[0].row_index if ti+1<len(tds) and tds[ti+1].MethodList else len(methods)+1
    for t in range(ms,me): mowner[t]=str(td.TypeName)

for mi,m in enumerate(methods):
    if not m.Rva: continue
    try:
        data=pe.get_data(m.Rva, 0x8000)
        if data is None: continue
        body=CilMethodBody(BufReader(data))
    except Exception:
        continue
    hits=[]
    for ins in body.instructions:
        o=ins.operand
        if o is not None and hasattr(o,"value") and getattr(o,"table",None)==0x0A:
            if o.value in wanted:
                hits.append((ins.offset, wanted[o.value]))
    if hits:
        print("CALLSITE %s::%s rva=%s" % (mowner.get(mi+1,"?"), m.Name, hex(m.Rva)))
        for off,name in hits: print("    IL_%04x %s" % (off,name))
