import sys, struct
import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase

SRC = r"__STEAM_DIR__/steamapps/common/35MM/35MM_Data/Managed/Assembly-UnityScript.dll"
DST = r"__WORKSPACE__/35MM_test/35MM_Data/Managed/Assembly-UnityScript.dll"
FIELD_TOK = 0x040005D8  # TextSizeInt

class BufReader(CilMethodBodyReaderBase):
    def __init__(self, buf): self.buf=buf; self.off=0
    def read(self,n):
        b=self.buf[self.off:self.off+n]; self.off+=len(b); return b
    def tell(self): return self.off
    def seek(self,o): self.off=o; return o

pe = dnfile.dnPE(SRC)
mdt = pe.net.mdtables
tds = mdt.TypeDef.rows
methods = mdt.MethodDef.rows

raw = bytearray(open(SRC, "rb").read())

target = {}
for ti, td in enumerate(tds):
    if str(td.TypeName) != "Subtitles_controller":
        continue
    ms = td.MethodList[0].row_index
    me = tds[ti+1].MethodList[0].row_index if ti+1 < len(tds) and tds[ti+1].MethodList else len(methods)+1
    for t in range(ms, me):
        target[str(methods[t-1].Name)] = methods[t-1]
print("Subtitles_controller methods:", len(target))

NEW_SIZE = {
    "DefaultTextSize": 26,
    "SmallTextSize": 29,
    "MaxTextSize": 24,
    "MaxTextSize_Max": 23,
}

for name, size in NEW_SIZE.items():
    m = target[name]
    rva = m.Rva
    foff = pe.get_offset_from_rva(rva)
    data = pe.get_data(rva, 0x400)
    body = CilMethodBody(BufReader(data))
    ins = list(body.instructions)
    patched = False
    for i, ins2 in enumerate(ins[:-1]):
        if ins2.opcode.name == "ldarg.0":
            nxt = ins[i+1]
            o = nxt.operand
            if o is not None and getattr(o, "table", None) == 0x04 and o.value == FIELD_TOK:
                off_ldarg = foff + ins2.offset
                off_ldfld = foff + nxt.offset
                raw[off_ldarg] = 0x00
                raw[off_ldfld] = 0x20
                raw[off_ldfld+1:off_ldfld+5] = struct.pack("<i", size)
                patched = True
                print("patched %-16s file off 0x%X rva 0x%X size %d" % (name, off_ldarg, rva, size))
                break
    if not patched:
        print("NOT PATCHED:", name)

open(DST, "wb").write(raw)
print("written:", DST, len(raw), "bytes")

pe2 = dnfile.dnPE(DST)
mdt2 = pe2.net.mdtables
tds2 = mdt2.TypeDef.rows
methods2 = mdt2.MethodDef.rows
for ti, td in enumerate(tds2):
    if str(td.TypeName) != "Subtitles_controller":
        continue
    ms = td.MethodList[0].row_index
    me = tds2[ti+1].MethodList[0].row_index if ti+1 < len(tds2) and tds2[ti+1].MethodList else len(methods2)+1
    for t in range(ms, me):
        nm = str(methods2[t-1].Name)
        if nm in NEW_SIZE:
            d2 = pe2.get_data(tds2[ti].TypeName and methods2[t-1].Rva, 0x200)
            b2 = CilMethodBody(BufReader(d2))
            print("VERIFY", nm, [(i.opcode.name, getattr(i.operand, "value", i.operand)) for i in b2.instructions[:8]])
