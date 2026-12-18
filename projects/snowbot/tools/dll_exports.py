import struct, sys

p = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
d = open(p, 'rb').read()
pe = struct.unpack_from('<I', d, 0x3C)[0]
numsec = struct.unpack_from('<H', d, pe + 6)[0]
optsize = struct.unpack_from('<H', d, pe + 20)[0]
opt = pe + 24
magic = struct.unpack_from('<H', d, opt)[0]
ddir = opt + (112 if magic == 0x20b else 96)
exp_rva, exp_size = struct.unpack_from('<II', d, ddir)
sec = opt + optsize
secs = []
for i in range(numsec):
    vsize, vaddr, rawsize, rawptr = struct.unpack_from('<IIII', d, sec + i * 40 + 8)
    secs.append((vaddr, vsize, rawptr, rawsize))
def rva2off(rva):
    for vaddr, vsize, rawptr, rawsize in secs:
        if vaddr <= rva < vaddr + max(vsize, rawsize):
            return rawptr + (rva - vaddr)
off = rva2off(exp_rva)
f = struct.unpack_from('<IIHHIIIIIII', d, off)
nnames = f[7]; addrnames = f[9]
onm = rva2off(addrnames)
names = []
for i in range(nnames):
    nrva = struct.unpack_from('<I', d, onm + 4 * i)[0]
    no = rva2off(nrva)
    end = d.index(b'\x00', no)
    names.append(d[no:end].decode('ascii', 'replace'))
print('exports', len(names))
for n in names:
    print(n)
