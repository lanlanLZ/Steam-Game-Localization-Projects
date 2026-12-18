import sys
import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase

DLL = sys.argv[1]
TARGET = sys.argv[2]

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
mrefs = mdt.MemberRef.rows
trefs = mdt.TypeRef.rows

fowner = {}
mowner = {}
for ti, td in enumerate(tds):
    fs = td.FieldList[0].row_index if td.FieldList else 0
    fe = tds[ti+1].FieldList[0].row_index if ti + 1 < len(tds) and tds[ti+1].FieldList else len(fields) + 1
    for t in range(fs, fe):
        fowner[t] = str(td.TypeName)
    ms = td.MethodList[0].row_index if td.MethodList else 0
    me = tds[ti+1].MethodList[0].row_index if ti + 1 < len(tds) and tds[ti+1].MethodList else len(methods) + 1
    for t in range(ms, me):
        mowner[t] = str(td.TypeName)

def clsname(coded):
    try:
        row = coded.row
        tn = getattr(row, "TypeName", None)
        if tn is not None:
            ns = getattr(row, "TypeNamespace", None)
            ns = str(ns) if ns is not None else ""
            return (ns + "." + str(tn)) if ns else str(tn)
    except Exception:
        pass
    return "?"

def resolve(tok):
    tbl = tok.table; rid = tok.rid
    try:
        if tbl == 0x0A:
            r = mrefs[rid - 1]
            return clsname(r.Class) + "::" + str(r.Name)
        if tbl == 0x06:
            return mowner.get(rid, "?") + "::" + str(methods[rid - 1].Name)
        if tbl == 0x04:
            return fowner.get(rid, "?") + "::" + str(fields[rid - 1].Name)
        if tbl == 0x01:
            r = trefs[rid - 1]
            ns = str(r.TypeNamespace); n = str(r.TypeName)
            return (ns + "." + n) if ns else n
        if tbl == 0x02:
            return "type " + str(tds[rid - 1].TypeName)
        if tbl == 0x70:
            try:
                us = pe.net.user_strings.get(rid)
                return repr(str(us))
            except Exception:
                return "userstr"
    except Exception as e:
        return "tok(0x%08X) err=%s" % (tok.value, e)
    return "tok(0x%08X)" % tok.value

# locate method
owner, name = (TARGET.split("::") + [""])[:2]
found = None
for ti, td in enumerate(tds):
    if owner and str(td.TypeName) != owner:
        continue
    ms = td.MethodList[0].row_index if td.MethodList else 0
    me = tds[ti+1].MethodList[0].row_index if ti + 1 < len(tds) and tds[ti+1].MethodList else len(methods) + 1
    for t in range(ms, me):
        if 1 <= t <= len(methods) and (not name or str(methods[t-1].Name) == name):
            found = methods[t-1]; break
    if found: break
if not found:
    print("NOT FOUND", TARGET); sys.exit(1)
print("== %s::%s rva %s" % (owner, name, hex(found.Rva)))
data = pe.get_data(found.Rva, 0x20000)
body = CilMethodBody(BufReader(data))
for ins in body.instructions:
    op = ins.opcode.name
    o = ins.operand
    if o is None:
        print("IL_%04x %-16s" % (ins.offset, op))
    elif hasattr(o, "table"):
        print("IL_%04x %-16s %s" % (ins.offset, op, resolve(o)))
    else:
        print("IL_%04x %-16s %s" % (ins.offset, op, repr(o)))
