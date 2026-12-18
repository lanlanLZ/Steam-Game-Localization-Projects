import sys
import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase

DLL, CLS = sys.argv[1], sys.argv[2]

class BufReader(CilMethodBodyReaderBase):
    def __init__(self, buf): self.buf = buf; self.off = 0
    def read(self, n):
        b = self.buf[self.off:self.off + n]; self.off += len(b); return b
    def tell(self): return self.off
    def seek(self, off): self.off = off; return off

pe = dnfile.dnPE(DLL)
mdt = pe.net.mdtables
# field names
fields = [str(r.Name) for r in mdt.Field.rows]
methods = mdt.MethodDef.rows

# find TypeDef named CLS
td = None
for r in mdt.TypeDef.rows:
    if str(r.TypeName) == CLS:
        td = r; break
print("TypeDef", CLS, "found", td is not None)
fi0, fi_n = int(td.FieldList.row_index if hasattr(td.FieldList,'row_index') else 1), None
mi0 = int(td.MethodList.row_index if hasattr(td.MethodList,'row_index') else 1)
print("FieldList row_index", fi0, "MethodList", mi0)
# dnfile TypeDef: FieldList/MethodList are coded indexes with .row_index? inspect
print("attrs", [a for a in dir(td) if not a.startswith("_")])
