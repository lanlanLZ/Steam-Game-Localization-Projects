import ctypes, ctypes.wintypes as wt, sys

pid = int(sys.argv[1])
words = ["继续", "设置", "新游戏", "退出", "亮度"]
k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD), ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD), ('Protect', wt.DWORD), ('Type', wt.DWORD)]
h = k32.OpenProcess(0x0410, False, pid)
pats = {w: w.encode('utf-16-le') for w in words}
res = {w: 0 for w in words}
buf = ctypes.create_string_buffer(1 << 20)
addr = 0; mbi = MBI()
while k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
    base = mbi.BaseAddress or 0; size = mbi.RegionSize
    if mbi.State == 0x1000 and size > 0 and (mbi.Protect & 0xEE) and not (mbi.Protect & 0x101):
        off = 0
        while off < size:
            want = min(1 << 20, size - off); r = ctypes.c_size_t(0)
            if not k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(r)) or r.value == 0:
                break
            d = buf.raw[:r.value]
            for w, p in pats.items():
                c = d.count(p)
                if c:
                    res[w] += c
            off += want
    addr = base + size
    if addr > 0x7FFFFFFFFFFF:
        break
print(res)
