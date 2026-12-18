import ctypes, ctypes.wintypes as wt, sys, struct

pid = int(sys.argv[1]); target = int(sys.argv[2], 0); context = 160
k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD), ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD), ('Protect', wt.DWORD), ('Type', wt.DWORD)]
READABLE = 0x02 | 0x04 | 0x08 | 0x20 | 0x40 | 0x80
h = k32.OpenProcess(0x0400 | 0x0010, False, pid)
buf = ctypes.create_string_buffer(1 << 20)
pat = struct.pack('<Q', target)
addr = 0; mbi = MBI(); hits = []
while k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
    base = mbi.BaseAddress or 0; size = mbi.RegionSize
    if mbi.State == 0x1000 and size > 0 and (mbi.Protect & READABLE) and not (mbi.Protect & 0x101):
        off = 0
        while off < size:
            want = min(1 << 20, size - off)
            read = ctypes.c_size_t(0)
            if not k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(read)) or read.value == 0:
                break
            data = buf.raw[:read.value]
            i = data.find(pat)
            while i >= 0:
                hits.append(base + off + i)
                i = data.find(pat, i + 1)
            off += want
    addr = base + size
    if addr > 0x7FFFFFFFFFFF:
        break

print('hits', len(hits), [hex(x) for x in hits[:10]])
for h_addr in hits[:3]:
    print('=== around', hex(h_addr))
    start = h_addr - context
    read = ctypes.c_size_t(0)
    b = ctypes.create_string_buffer(context * 2)
    if k32.ReadProcessMemory(h, ctypes.c_void_p(start), b, context * 2, ctypes.byref(read)):
        data = b.raw[:read.value]
        for r in range(0, len(data), 16):
            bs = data[r:r+16]
            hexs = ' '.join(f'{x:02X}' for x in bs)
            asc = ''.join(chr(x) if 32 <= x < 127 else '.' for x in bs)
            print(f'{start + r:012X}  {hexs:<48}  {asc}')
