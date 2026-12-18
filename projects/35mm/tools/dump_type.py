import sys
import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase

DLL = sys.argv[1]
WANT = sys.argv[2].split(",")
METHODS = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else []

class BufReader(CilMethodBodyReaderBase):
    def __init__(self, buf): self.buf = buf; self.off = 0
    def read(self, n):
        b = self.buf[self.off:self.off + n]; self.off += len(b); return b
    def tell(self): return self.off
    def seek(self, off): self.off = off; return off

pe = dnfile.dnPE(DLL)
mdt = pe.net.mdtables
tds = mdt.TypeDef.rows
fields = mdt.Field.rows
methods = mdt.MethodDef.rows

def field_range(td, idx):
    start = td.FieldList[0].row_index if td.FieldList else 0
    end = tds[idx + 1].FieldList[0].row_index if idx + 1 < len(tds) and tds[idx + 1].FieldList else len(fields) + 1
    return start, end

def method_range(td, idx):
    start = td.MethodList[0].row_index if td.MethodList else 0
    end = tds[idx + 1].MethodList[0].row_index if idx + 1 < len(tds) and tds[idx + 1].MethodList else len(methods) + 1
    return start, end

for idx, td in enumerate(tds):
    name = str(td.TypeName)
    if name not in WANT:
        continue
    print("====", name)
    fs, fe = field_range(td, idx)
    for t in range(fs, fe):
        if 1 <= t <= len(fields):
            f = fields[t - 1]
            print("  field", t, str(f.Name), str(f.Signature) if f.Signature else "")
    ms, me = method_range(td, idx)
    for t in range(ms, me):
        if 1 <= t <= len(methods):
            m = methods[t - 1]
            print("  method", t, str(m.Name), "rva", hex(m.Rva) if m.Rva else 0)
