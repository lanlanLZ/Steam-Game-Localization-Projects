import ctypes, ctypes.wintypes as wt, sys, struct, json, os
import numpy as np

pid = int(sys.argv[1])
out_path = sys.argv[2]
limit_mb = int(sys.argv[3]) if len(sys.argv) > 3 else 0

k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD), ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD), ('Protect', wt.DWORD), ('Type', wt.DWORD)]

READABLE = 0x02 | 0x04 | 0x08 | 0x20 | 0x40 | 0x80
h = k32.OpenProcess(0x0400 | 0x0010, False, pid)
if not h:
    print('open failed'); sys.exit(1)

def regions():
    addr = 0; mbi = MBI()
    while k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
        base = mbi.BaseAddress or 0; size = mbi.RegionSize
        if mbi.State == 0x1000 and size > 0 and (mbi.Protect & READABLE) and not (mbi.Protect & 0x101):
            yield base, size
        addr = base + size
        if addr > 0x7FFFFFFFFFFF:
            break

buf = ctypes.create_string_buffer(1 << 20)

def read_chunks():
    for base, size in regions():
        off = 0
        while off < size:
            want = min(1 << 20, size - off)
            read = ctypes.c_size_t(0)
            if not k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(read)) or read.value == 0:
                break
            yield base + off, buf.raw[:read.value]
            off += want

# ---------- pass 1: collect UTF-16 ASCII string starts ----------
starts = []
chars = []
total = 0
for a, data in read_chunks():
    total += len(data)
    if limit_mb and total > limit_mb * 1024 * 1024:
        break
    n = len(data) & ~1
    if n < 32:
        continue
    arr = np.frombuffer(data[:n], dtype=np.uint8)
    even = arr[0::2]; odd = arr[1::2]
    valid = (even >= 0x20) & (even < 0x7f) & (odd == 0)
    if not valid.any():
        continue
    pad = np.concatenate(([0], valid.view(np.int8), [0]))
    d = np.diff(pad)
    rs = np.flatnonzero(d == 1); re = np.flatnonzero(d == -1)
    lens = re - rs
    keep = lens >= 2
    rs = rs[keep]; lens = lens[keep]
    starts.append(a + 2 * rs.astype(np.int64))
    chars.append(lens.astype(np.int32))

if not starts:
    print('no strings'); sys.exit(1)
starts = np.concatenate(starts); chars = np.concatenate(chars)
order = np.argsort(starts)
starts = starts[order]; chars = chars[order]
print('strings', len(starts), 'scanned MB', total // (1024*1024), flush=True)
min_start = int(starts[0]); max_start = int(starts[-1]) + 1024

# ---------- pass 2: find FString structs and triples ----------
results = {}
total = 0
for a, data in read_chunks():
    total += len(data)
    if limit_mb and total > limit_mb * 1024 * 1024:
        break
    n8 = len(data) & ~7
    if n8 < 64:
        continue
    a64 = np.frombuffer(data[:n8], dtype=np.uint64)
    a32 = np.frombuffer(data[:len(data) & ~3], dtype=np.int32)
    N = len(a64)
    lens = np.zeros(N, dtype=np.int32)
    lens_arr = a32[2::2]
    k = min(N, len(lens_arr))
    lens[:k] = lens_arr[:k]
    m = (lens >= 1) & (lens <= 600) & (a64 >= min_start) & (a64 <= max_start)
    idxs = np.flatnonzero(m)
    if len(idxs) == 0:
        continue
    sel = idxs
    pos = np.searchsorted(starts, a64[sel])
    pos = np.clip(pos, 0, len(starts) - 1)
    good = (starts[pos] == a64[sel]) & (chars[pos] + 1 == lens[sel])
    fs = np.zeros(N, dtype=bool)
    fs[sel[good]] = True
    # triple patterns: (ns, key, value) gaps in 8-byte slots
    for g1, g2 in ((2, 2), (2, 3), (3, 2), (3, 3)):
        if fs.size <= g1 + g2:
            continue
        tri = fs[:fs.size - g1 - g2] & fs[g1:fs.size - g2] & fs[g1 + g2:]
        cand = np.flatnonzero(tri)
        if len(cand) == 0:
            continue
        for i in cand:
            p1 = int(a64[i]); p2 = int(a64[i + g1]); p3 = int(a64[i + g1 + g2])
            n1 = int(lens[i]); n2 = int(lens[i + g1]); n3 = int(lens[i + g1 + g2])
            results.setdefault(p1, (n1, p2, n2, p3, n3, a + 8 * int(i), (g1, g2)))
print('candidate triples', len(results), flush=True)

# fetch strings for candidates
def fetch(addr, nchars):
    read = ctypes.c_size_t(0)
    b = ctypes.create_string_buffer(nchars * 2 + 2)
    if not k32.ReadProcessMemory(h, ctypes.c_void_p(addr), b, nchars * 2 + 2, ctypes.byref(read)):
        return None
    return b.raw[:nchars * 2].decode('utf-16-le', 'replace')

entries = []
for p1, (n1, p2, n2, p3, n3, loc, gaps) in results.items():
    ns = fetch(p1, n1 - 1) or ''
    key = fetch(p2, n2 - 1) or ''
    val = fetch(p3, n3 - 1) or ''
    if not key or not val:
        continue
    if any(c in key for c in ' \t') or len(key) > 90:
        continue
    if len(ns) > 40:
        continue
    entries.append({'ns': ns, 'key': key, 'en': val, 'loc': loc, 'gaps': list(gaps)})
print('entries', len(entries), flush=True)
json.dump(entries, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', out_path)
