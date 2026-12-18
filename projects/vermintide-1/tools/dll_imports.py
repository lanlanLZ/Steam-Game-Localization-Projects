import struct, sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
base = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas"

def pe_imports(path):
    d = open(path,'rb').read()
    e = struct.unpack_from('<I', d, 0x3C)[0]
    opt = e+24
    magic = struct.unpack_from('<H', d, opt)[0]
    dd = opt + (96 if magic==0x10b else 112)
    imp_rva, imp_size = struct.unpack_from('<II', d, dd+8)
    exp_rva, exp_size = struct.unpack_from('<II', d, dd+0)
    def rva2off(rva):
        nsec = struct.unpack_from('<H', d, e+6)[0]
        for i in range(nsec):
            o = opt + 224 + i*40
            vsize, vaddr, rsize, raddr = struct.unpack_from('<IIII', d, o+8)
            if vaddr <= rva < vaddr + max(vsize, rsize):
                return raddr + (rva - vaddr), vaddr
        return None, None
    print(f"\n=== {path.split(chr(92))[-1]} imports ===")
    off,_ = rva2off(imp_rva)
    while off:
        ilt, ts, fc, name_rva, iat = struct.unpack_from('<IIIII', d, off)
        if name_rva == 0: break
        no,_ = rva2off(name_rva)
        name = d[no:d.find(b'\0', no)].decode('latin1')
        funcs = []
        if ilt:
            fo,_ = rva2off(ilt)
            while True:
                v = struct.unpack_from('<I', d, fo)[0]
                if v == 0: break
                if v & 0x80000000:
                    funcs.append(f"#{v & 0x7fffffff}")
                else:
                    fn,_ = rva2off(v)
                    if fn: funcs.append(d[fn+2:d.find(b'\0', fn+2)].decode('latin1'))
                fo += 4
        print(f"  {name}: {len(funcs)} funcs")
        print("    ", ", ".join(funcs[:40]))
        off += 20
    # exports
    if exp_size:
        eo,_ = rva2off(exp_rva)
        nfun, nnames = struct.unpack_from('<II', d, eo+20)[0], struct.unpack_from('<II', d, eo+24)[0]
        print(f"  exports: {nfun} funcs, {nnames} names")
        names_off,_ = rva2off(struct.unpack_from('<I', d, eo+32)[0])
        out=[]
        for i in range(min(nnames,40)):
            nrva = struct.unpack_from('<I', d, names_off+i*4)[0]
            no,_ = rva2off(nrva)
            out.append(d[no:d.find(b'\0', no)].decode('latin1'))
        print("    ", ", ".join(out))

for f in ["ali213.dll","D3D9.dll"]:
    pe_imports(base + "\\" + f)
