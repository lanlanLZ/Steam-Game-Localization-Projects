import struct, sys, os, mmap, tempfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def murmur64a(data: bytes, seed=0):
    m = 0xc6a4a7935bd1e995; r = 47; mask = (1<<64)-1
    h = (seed ^ (len(data) * m)) & mask
    n = len(data)//8
    for i in range(n):
        k = struct.unpack_from('<Q', data, i*8)[0]
        k = (k*m) & mask; k ^= k >> r; k = (k*m) & mask
        h ^= k; h = (h*m) & mask
    tail = data[n*8:]
    if tail:
        for i,b in enumerate(tail): h ^= b << (8*i)
        h = (h*m) & mask
    h ^= h >> r; h = (h*m) & mask; h ^= h >> r
    return h

names = [
 "materials/fonts/hell_shark_font", "materials/fonts/gw_fonts", "materials/fonts/arial",
 "fonts/hell_shark", "gui/fonts/hell_shark", "hell_shark",
 "fonts/gw_body_32", "materials/fonts/gw_body_32", "gw_body_32",
]
hashes = {n: murmur64a(n.encode()) for n in names}
for n,h in hashes.items():
    print(f"{n:40s} {h:016x}")

tmpdir = tempfile.gettempdir()
files = []
for root, dirs, fs in os.walk(tmpdir):
    for f in fs:
        if f.startswith("bundle_") and f.endswith(".bin"):
            files.append(os.path.join(root,f))
print("temp bundles:", files)
for fp in files:
    with open(fp,'rb') as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        for n,h in hashes.items():
            pat = struct.pack('<Q', h)
            i = mm.find(pat)
            if i != -1:
                print(f"  HIT {os.path.basename(fp)} {n} at {i:#x}")
                print("    ctx:", mm[max(0,i-48):i+64].hex(' '))
        mm.close()
