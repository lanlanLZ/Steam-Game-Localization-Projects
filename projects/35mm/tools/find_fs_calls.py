import sys
import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase

DLL = sys.argv[1]
TARGETS = sys.argv[2].split(",")

class BufReader(CilMethodBodyReaderBase):
    def __init__(self, buf):
        self.buf = buf; self.off = 0
    def read(self, n):
        b = self.buf[self.off:self.off + n]; self.off += len(b); return b
    def tell(self): return self.off
    def seek(self, off):
        self.off = off; return off

pe = dnfile.dnPE(DLL)
mdt = pe.net.mdtables

def typename(row):
    try:
        tr = row.Class.row
        return (tr.TypeNamespace + "." if tr.TypeNamespace else "") + tr.TypeName
    except Exception:
        return "?"

targets = {}
for i, row in enumerate(mdt.MemberRef.rows):
    name = str(row.Name)
    if any(t in name for t in TARGETS):
        tok = 0x0A000000 | (i + 1)
        targets[tok] = (name, typename(row))
print("target memberrefs:", {hex(k): v for k, v in targets.items()})

hits = []
for i, row in enumerate(mdt.MethodDef.rows):
    if row.Rva == 0: continue
    try:
        data = pe.get_data(row.Rva, 0x10000)
    except Exception:
        continue
    try:
        body = CilMethodBody(BufReader(data))
    except Exception:
        continue
    insns = body.instructions
    for k, insn in enumerate(insns):
        if insn.opcode.name in ("call", "callvirt"):
            tok = getattr(insn.operand, "value", None)
            if tok in targets:
                hits.append((str(row.Name), insn.offset, insn.opcode.name, targets[tok], k, insns))
print("call sites:", len(hits))
for mname, off, op, tgt, k, insns in hits:
    print("=== method", mname, "il_%04x" % off, op, tgt)
    for j in range(max(0, k - 9), min(len(insns), k + 4)):
        print("   ", insns[j])
