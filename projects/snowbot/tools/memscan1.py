import ctypes, ctypes.wintypes as wt, sys, json, os, re

pid = int(sys.argv[1])

k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p),
                ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD),
                ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD),
                ('Protect', wt.DWORD),
                ('Type', wt.DWORD)]

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
MEM_COMMIT = 0x1000
PAGE_GUARD = 0x100
PAGE_NOACCESS = 0x01
PAGE_READONLY = 0x02
PAGE_READWRITE = 0x04
PAGE_WRITECOPY = 0x08
PAGE_EXECUTE_READ = 0x20
PAGE_EXECUTE_READWRITE = 0x40
PAGE_EXECUTE_WRITECOPY = 0x80

h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
if not h:
    print('open failed', ctypes.get_last_error()); sys.exit(1)

regions = []
addr = 0
mbi = MEMORY_BASIC_INFORMATION()
while k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
    base = mbi.BaseAddress or 0
    size = mbi.RegionSize
    if mbi.State == MEM_COMMIT and size > 0:
        prot = mbi.Protect
        readable = (prot & (PAGE_READONLY | PAGE_READWRITE | PAGE_WRITECOPY | PAGE_EXECUTE_READ | PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY)) and not (prot & PAGE_GUARD) and not (prot & PAGE_NOACCESS)
        if readable:
            regions.append((base, size, prot))
    addr = base + size
    if addr > 0x7FFFFFFFFFFF:
        break

print('pid', pid, 'readable regions', len(regions), 'total MB', sum(r[1] for r in regions) // (1024*1024))

buf = ctypes.create_string_buffer(1 << 20)
dumped = 0
strings = []
# scan in 1MB chunks, keep bytes region-wise
for base, size, prot in regions:
    if size > 512 * 1024 * 1024:
        continue
    off = 0
    chunk = bytearray()
    got = 0
    while off < size:
        want = min(1 << 20, size - off)
        read = ctypes.c_size_t(0)
        ok = k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(read))
        if not ok or read.value == 0:
            break
        chunk += buf.raw[:read.value]
        got += read.value
        off += want
    if got:
        dumped += got
        strings.append((base, bytes(chunk)))

print('dumped MB', dumped // (1024*1024))

# search for UTF-16 keywords
keywords = ['Settings', 'Continue', 'Quit', 'Resolution', 'Language', 'Graphics', 'Sound', 'New Game', 'Play']
for kw in keywords:
    pat = kw.encode('utf-16-le')
    tot = 0
    hits = []
    for base, data in strings:
        i = 0
        while True:
            i = data.find(pat, i)
            if i < 0:
                break
            tot += 1
            if len(hits) < 3:
                hits.append(base + i)
            i += 2
    print(f'{kw}: {tot} hits', [hex(x) for x in hits])
