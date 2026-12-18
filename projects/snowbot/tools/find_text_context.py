import ctypes, ctypes.wintypes as wt, sys

pid = int(sys.argv[1]); text = sys.argv[2]; out_path = sys.argv[3]
k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p),
                ('AllocationProtect', wt.DWORD), ('RegionSize', ctypes.c_size_t),
                ('State', wt.DWORD), ('Protect', wt.DWORD), ('Type', wt.DWORD)]
h = k32.OpenProcess(0x0410, False, pid)
READABLE = 0xEE
pat = text.encode('utf-16-le')
addrs = []
buf = ctypes.create_string_buffer(1 << 20)
addr = 0; mbi = MBI()
while k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
    base = mbi.BaseAddress or 0; size = mbi.RegionSize
    if mbi.State == 0x1000 and size > 0 and (mbi.Protect & READABLE) and not (mbi.Protect & 0x101):
        off = 0
        while off < size:
            want = min(1 << 20, size - off); r = ctypes.c_size_t(0)
            if not k32.ReadProcessMemory(h, ctypes.c_void_p(base + off), buf, want, ctypes.byref(r)) or r.value == 0:
                break
            d = buf.raw[:r.value]
            i = d.find(pat)
            while i >= 0:
                addrs.append(base + off + i)
                i = d.find(pat, i + 2)
            off += want
    addr = base + size
    if addr > 0x7FFFFFFFFFFF:
        break

lines = [f'text={text!r} hits={len(addrs)} ' + ' '.join(hex(a) for a in addrs[:10])]
for a in addrs[:6]:
    start = a - 192
    b = ctypes.create_string_buffer(448); r = ctypes.c_size_t(0)
    if not k32.ReadProcessMemory(h, ctypes.c_void_p(start), b, 448, ctypes.byref(r)):
        continue
    d = b.raw[:r.value]
    lines.append(f'==== around {hex(a)}')
    for off in range(0, len(d) - 16, 16):
        bs = d[off:off+16]
        hexs = ' '.join(f'{x:02X}' for x in bs)
        asc = ''.join(chr(x) if 32 <= x < 127 else '.' for x in bs)
        u = bs.decode('utf-16-le', 'replace')
        u = ''.join(c if (c.isprintable()) else '.' for c in u)
        lines.append(f'{start+off:012X}  {hexs:<48}  {asc:<16}  {u}')
open(out_path, 'w', encoding='utf-8').write('\n'.join(lines))
print('hits', len(addrs), '->', out_path)
