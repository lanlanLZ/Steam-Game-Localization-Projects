import re, struct, sys
p = r"__USER_HOME__\Downloads\Warhammer.End.Times.Vermintide.ALI213.CHS.V.1.0-ALI213\Warhammer.End.Times.Vermintide.ALI213.CHS.V.1.0-ALI213.exe"
d = open(p, 'rb').read()
print("size", len(d))

# PE sections
e_lfanew = struct.unpack_from('<I', d, 0x3C)[0]
print("e_lfanew", hex(e_lfanew), d[e_lfanew:e_lfanew+4])
nsec = struct.unpack_from('<H', d, e_lfanew+6)[0]
opt = e_lfanew+24
print("sections", nsec)
secs=[]
for i in range(nsec):
    off = opt + 224 + i*40
    name = d[off:off+8].rstrip(b'\0').decode('latin1')
    vsize, vaddr, rsize, raddr = struct.unpack_from('<IIII', d, off+8)
    secs.append((name, vaddr, vsize, raddr, rsize))
    print(f"  {name:8s} vaddr={vaddr:#x} vsize={vsize:#x} raddr={raddr:#x} rsize={rsize:#x}")

# signatures
for sig, name in [(b'PK\x03\x04','zip'),(b'7z\xbc\xaf\x27\x1c','7z'),(b'Rar!\x1a\x07','rar'),(b'\x1f\x8b\x08','gzip'),(b'MSCF','cab'),(b'Inno','inno')]:
    i = d.find(sig, 0x1000)
    print(name, hex(i) if i>=0 else -1)

# ascii strings of interest
strs = re.findall(rb'[\x20-\x7e]{5,}', d)
pat = re.compile(rb'(bundle|binaries|\.patch|strings|locali|Chinese|chs|CHS|\.dll|\.exe|resource_packages|vermintide|Launcher)', re.I)
hits = [s for s in strs if pat.search(s)]
print("interesting strings:", len(hits))
seen=set()
for s in hits:
    t=s.decode('latin1')
    if t in seen: continue
    seen.add(t)
    print("   ", t[:150])
