import ctypes, ctypes.wintypes as wt, sys, struct

pid = int(sys.argv[1])
k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD), ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD), ('Protect', wt.DWORD), ('Type', wt.DWORD)]

MEM_COMMIT = 0x1000
PAGE_GUARD = 0x100
PAGE_NOACCESS = 0x01
READABLE = 0x02 | 0x04 | 0x08 | 0x20 | 0x40 | 0x80

h = k32.OpenProcess(0x0400 | 0x0010, False, pid)
if not h:
    print('open failed', ctypes.get_last_error()); sys.exit(1)

MAGIC = bytes([0x0E, 0x33, 0x74, 0x2E, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
buf = ctypes.create_string_buffer(1 << 20)
addr = 0
mbi = MBI()
found = []
regions = 0
while k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
    base = mbi.BaseAddress or 0
    size = mbi.RegionSize
    if mbi.State == MEM_COMMIT and size > 0 and (mbi.Protect & READABLE) and not (mbi.Protect & (PAGE_GUARD | PAGE_NOACCESS)):
        regions += 1
        off = 0
        while off < size:
            want = min(1 << 20, size - off)
            read = ctypes.c_size_t(0)
            if not k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(read)) or read.value == 0:
                break
            chunk = buf.raw[:read.value]
            i = chunk.find(MAGIC)
            while i >= 0:
                found.append(base + off + i)
                i = chunk.find(MAGIC, i + 1)
            off += want
    addr = base + size
    if addr > 0x7FFFFFFFFFFF:
        break

print('regions', regions, 'magic hits', len(found))
for f in found[:20]:
    print(hex(f))
