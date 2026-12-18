import ctypes, ctypes.wintypes as wt, sys, json
import numpy as np

pid = int(sys.argv[1]); out_path = sys.argv[2]
k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD), ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD), ('Protect', wt.DWORD), ('Type', wt.DWORD)]
READABLE = 0x02 | 0x04 | 0x08 | 0x20 | 0x40 | 0x80
h = k32.OpenProcess(0x0410, False, pid)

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
def chunks():
    for base, size in regions():
        off = 0
        while off < size:
            want = min(1 << 20, size - off)
            r = ctypes.c_size_t(0)
            if not k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(r)) or r.value == 0:
                break
            yield base + off, buf.raw[:r.value]
            off += want

starts = []; chars = []
for a, data in chunks():
    n = len(data) & ~1
    if n < 32: continue
    arr = np.frombuffer(data[:n], dtype=np.uint8)
    even = arr[0::2]; odd = arr[1::2]
    valid = (even >= 0x20) & (even < 0x7f) & (odd == 0)
    if not valid.any(): continue
    pad = np.concatenate(([0], valid.view(np.int8), [0]))
    d = np.diff(pad)
    rs = np.flatnonzero(d == 1); re = np.flatnonzero(d == -1)
    lens = re - rs
    keep = lens >= 1
    starts.append(a + 2 * rs[keep].astype(np.int64))
    chars.append(lens[keep].astype(np.int32))

starts = np.concatenate(starts); chars = np.concatenate(chars)
order = np.argsort(starts); starts = starts[order]; chars = chars[order]
print('strings', len(starts), flush=True)
min_start = int(starts[0]); max_start = int(starts[-1]) + 4096

def fetch(addr, nchars):
    r = ctypes.c_size_t(0)
    b = ctypes.create_string_buffer(nchars * 2 + 4)
    if not k32.ReadProcessMemory(h, ctypes.c_void_p(addr), b, nchars * 2 + 4, ctypes.byref(r)):
        return None
    return b.raw[:nchars * 2].decode('utf-16-le', 'replace')

found = {}
for a, data in chunks():
    n8 = len(data) & ~7
    if n8 < 128: continue
    a64 = np.frombuffer(data[:n8], dtype=np.uint64)
    a32 = np.frombuffer(data[:len(data) & ~3], dtype=np.int32)
    N = len(a64)
    lens = np.zeros(N, dtype=np.int32)
    la = a32[2::2]; k = min(N, len(la)); lens[:k] = la[:k]
    m = (lens >= 2) & (lens <= 700) & (a64 >= min_start) & (a64 <= max_start)
    idxs = np.flatnonzero(m)
    if len(idxs) == 0: continue
    pos = np.clip(np.searchsorted(starts, a64[idxs]), 0, len(starts) - 1)
    good = (starts[pos] == a64[idxs]) & (chars[pos] + 1 == lens[idxs])
    fs = np.zeros(N, dtype=bool)
    fs[idxs[good]] = True
    # key at i, value at i+3 slots (FTextKey = FString + hash => 24 bytes)
    if N <= 3: continue
    pair = fs[:N - 3] & fs[3:]
    cand = np.flatnonzero(pair)
    for i in cand:
        kp = int(a64[i]); kn = int(lens[i])
        vp = int(a64[i + 3]); vn = int(lens[i + 3])
        if kn - 1 < 2 or vn - 1 < 2:
            continue
        # namespace: FString at i-3 slots (optional)
        ns = ''
        if i >= 3:
            nsp = int(a64[i - 3]); nsn = int(lens[i - 3])
            if 1 <= nsn <= 33:
                s = fetch(nsp, nsn - 1)
                if s is not None and all(32 <= ord(c) < 127 for c in s) if s else False:
                    ns = s
        key = fetch(kp, kn - 1)
        val = fetch(vp, vn - 1)
        if not key or not val: continue
        if any(c in key for c in ' \t\r\n') or len(key) > 80: continue
        if len(ns) > 32: continue
        found.setdefault((ns, key), val)
print('pairs', len(found), flush=True)
out = [{'ns': ns, 'key': key, 'en': val} for (ns, key), val in found.items()]
json.dump(out, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', out_path)
