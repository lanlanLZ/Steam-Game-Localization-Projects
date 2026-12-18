import sys, os, mmap, tempfile, struct
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def find_runs(mm, minlen=40, lo=32, hi=0x3000):
    hits = []
    n = len(mm) - 4
    i = 0
    while i < n:
        v = struct.unpack_from('<I', mm, i)[0]
        if lo <= v <= hi:
            # try run
            j = i; last = v; cnt = 0
            while j + 4 <= n:
                w = struct.unpack_from('<I', mm, j)[0]
                if lo <= w <= hi and (cnt == 0 or w >= last):
                    last = w; cnt += 1; j += 4
                    if cnt >= minlen:
                        break
                else:
                    break
            if cnt >= minlen:
                hits.append((i, cnt))
                i = j
                continue
        i += 4
    return hits

tmpdir = tempfile.gettempdir()
files = []
for root, dirs, fs in os.walk(tmpdir):
    for f in fs:
        if f.startswith("bundle_") and f.endswith(".bin"):
            files.append(os.path.join(root,f))
for fp in files:
    with open(fp,'rb') as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        hits = find_runs(mm)
        print(os.path.basename(fp), "runs:", len(hits), hits[:10])
        for off, cnt in hits[:5]:
            print(f"  at {off:#x} count={cnt} first={struct.unpack_from('<5I',mm,off)}")
        mm.close()
