import ctypes, ctypes.wintypes as wt, sys, struct

pid = int(sys.argv[1]); text = sys.argv[2]
k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD), ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD), ('Protect', wt.DWORD), ('Type', wt.DWORD)]
READABLE = 0x02 | 0x04 | 0x08 | 0x20 | 0x40 | 0x80
h = k32.OpenProcess(0x0400 | 0x0010, False, pid)

def iter_regions():
    addr = 0; mbi = MBI()
    while k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
        base = mbi.BaseAddress or 0; size = mbi.RegionSize
        if mbi.State == 0x1000 and size > 0 and (mbi.Protect & READABLE) and not (mbi.Protect & 0x101):
            yield base, size
        addr = base + size
        if addr > 0x7FFFFFFFFFFF:
            break

def read(addr, n):
    b = ctypes.create_string_buffer(n); r = ctypes.c_size_t(0)
    if k32.ReadProcessMemory(h, ctypes.c_void_p(addr), b, n, ctypes.byref(r)):
        return b.raw[:r.value]
    return None

pat = text.encode('utf-16-le')
addrs = []
buf = ctypes.create_string_buffer(1 << 20)
for base, size in iter_regions():
    off = 0
    while off < size:
        want = min(1 << 20, size - off)
        r = ctypes.c_size_t(0)
        if not k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(r)) or r.value == 0:
            break
        d = buf.raw[:r.value]
        i = d.find(pat)
        while i >= 0:
            addrs.append(base + off + i)
            i = d.find(pat, i + 2)
        off += want
print('text hits', len(addrs), [hex(a) for a in addrs[:10]])

refs = []
for a in addrs:
    p = struct.pack('<Q', a)
    for base, size in iter_regions():
        off = 0
        while off < size:
            want = min(1 << 20, size - off)
            r = ctypes.c_size_t(0)
            if not k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(r)) or r.value == 0:
                break
            d = buf.raw[:r.value]
            i = d.find(p)
            while i >= 0:
                refs.append(base + off + i)
                i = d.find(p, i + 1)
            off += want
print('refs', len(refs), [hex(x) for x in refs[:10]])

def show(addr):
    data = read(addr - 96, 220)
    if not data:
        return
    for r in range(0, len(data) - 16, 16):
        bs = data[r:r + 16]
        hexs = ' '.join(f'{x:02X}' for x in bs)
        asc = ''.join(chr(x) if 32 <= x < 127 else '.' for x in bs)
        u16 = ''
        try:
            u16 = bs.decode('utf-16-le', 'replace').replace('\x00', '.')
        except Exception:
            pass
        print(f'{addr - 96 + r:012X}  {hexs:<48}  {asc:<16}  {u16}')

for r in refs[:4]:
    print('==== ref at', hex(r))
    show(r)
    print()
