import ctypes, ctypes.wintypes as wt, sys

pid = int(sys.argv[1]); addr = int(sys.argv[2], 0); length = int(sys.argv[3], 0); outpath = sys.argv[4]
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
h = k32.OpenProcess(0x0410, False, pid)
b = ctypes.create_string_buffer(length); r = ctypes.c_size_t(0)
ok = k32.ReadProcessMemory(h, ctypes.c_void_p(addr), b, length, ctypes.byref(r))
data = b.raw[:r.value] if ok else b''
lines = []
for off in range(0, len(data) - 16, 16):
    bs = data[off:off+16]
    hexs = ' '.join(f'{x:02X}' for x in bs)
    asc = ''.join(chr(x) if 32 <= x < 127 else '.' for x in bs)
    try:
        u = bs.decode('utf-16-le', 'replace')
        u = ''.join(c if (c.isprintable() and c != '\x00') else '.' for c in u)
    except Exception:
        u = ''
    lines.append(f'{addr+off:012X}  {hexs:<48}  {asc:<16}  {u}')
open(outpath, 'w', encoding='utf-8').write('\n'.join(lines))
print('wrote', outpath, len(data))
