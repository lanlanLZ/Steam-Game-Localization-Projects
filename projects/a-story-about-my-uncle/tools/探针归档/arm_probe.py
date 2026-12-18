import ctypes, ctypes.wintypes as wt, os, time, struct

k32 = ctypes.windll.kernel32
ntdll = ctypes.windll.ntdll

class PE(ctypes.Structure):
    _fields_ = [('dwSize', wt.DWORD), ('cntUsage', wt.DWORD), ('th32ProcessID', wt.DWORD),
                ('th32DefaultHeapID', ctypes.c_size_t), ('th32ModuleID', wt.DWORD),
                ('cntThreads', wt.DWORD), ('th32ParentProcessID', wt.DWORD),
                ('pcPriClassBase', wt.LONG), ('dwFlags', wt.DWORD),
                ('szExeFile', ctypes.c_wchar * 260)]

class TE(ctypes.Structure):
    _fields_ = [('dwSize', wt.DWORD), ('cntUsage', wt.DWORD), ('th32ThreadID', wt.DWORD),
                ('th32OwnerProcessID', wt.DWORD), ('tpBasePri', wt.LONG), ('tpDeltaPri', wt.LONG),
                ('dwFlags', wt.DWORD)]

def find_pid():
    snap = k32.CreateToolhelp32Snapshot(0x2, 0)
    pe = PE(); pe.dwSize = ctypes.sizeof(PE)
    pid = None
    if k32.Process32FirstW(snap, ctypes.byref(pe)):
        while True:
            if 'ASAMU-WIN32-SHIPPING' in pe.szExeFile.upper():
                pid = pe.th32ProcessID
                break
            if not k32.Process32NextW(snap, ctypes.byref(pe)):
                break
    k32.CloseHandle(snap)
    return pid

def read(proc, addr, size):
    buf = ctypes.create_string_buffer(size)
    n = ctypes.c_size_t(0)
    if not k32.ReadProcessMemory(proc, ctypes.c_void_p(addr), buf, size, ctypes.byref(n)):
        return None
    return buf.raw

def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]

def read_modules(proc, peb32):
    mods = []
    peb = read(proc, peb32, 0x200)
    if not peb:
        return mods
    ldr = u32(peb, 0x0C)
    head = ldr + 0x0C
    b = read(proc, head, 4)
    if not b:
        return mods
    cur = u32(b, 0)
    for _ in range(400):
        if cur == head:
            break
        ent = read(proc, cur, 0x60)
        if not ent:
            break
        base = u32(ent, 0x18)
        size = u32(ent, 0x20)
        nlen = struct.unpack_from('<H', ent, 0x24)[0]
        nptr = u32(ent, 0x28)
        name = ''
        if nptr and nlen:
            raw = read(proc, nptr, min(nlen, 520))
            if raw:
                name = raw.decode('utf-16-le', 'ignore')
        mods.append((base, size, name))
        b = read(proc, cur, 4)
        if not b:
            break
        cur = u32(b, 0)
    return mods

def thread_ids(pid):
    snap = k32.CreateToolhelp32Snapshot(0x4, 0)
    te = TE(); te.dwSize = ctypes.sizeof(TE)
    out = []
    if k32.Thread32First(snap, ctypes.byref(te)):
        while True:
            if te.th32OwnerProcessID == pid:
                out.append(te.th32ThreadID)
            if not k32.Thread32Next(snap, ctypes.byref(te)):
                break
    k32.CloseHandle(snap)
    return out

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work', 'threads.txt')
open(OUT, 'w', encoding='utf-8').close()

def log(s):
    with open(OUT, 'a', encoding='utf-8') as f:
        f.write(str(s) + '\n')

pid = None
deadline = time.time() + 900
while time.time() < deadline:
    pid = find_pid()
    if pid:
        break
    time.sleep(1)
if not pid:
    log('NO PROCESS')
    raise SystemExit
log('pid=%d' % pid)
proc = k32.OpenProcess(0x0410, False, pid)
peb = ctypes.c_void_p()
ntdll.NtQueryInformationProcess(proc, 26, ctypes.byref(peb), ctypes.sizeof(peb), None)
mods = read_modules(proc, peb.value or 0)
modmap = sorted(mods)
log('modules=%d' % len(modmap))
for base, size, name in modmap:
    log('  MOD 0x%08X-0x%08X %s' % (base, base + size, name))

def locate(eip):
    for base, size, name in modmap:
        if base <= eip < base + size:
            return '%s+0x%X' % (os.path.basename(name), eip - base)
    return '?'

start = time.time()
while time.time() - start < 180:
    tids = thread_ids(pid)
    if not tids:
        log('process gone')
        break
    log('=== t+%ds threads=%d ===' % (int(time.time() - start), len(tids)))
    for tid in tids:
        h = k32.OpenThread(0x0002 | 0x0008, False, tid)
        if not h:
            continue
        k32.Wow64SuspendThread(h)
        ctx = ctypes.create_string_buffer(716)
        struct.pack_into('<I', ctx, 0, 0x00010007)
        if k32.Wow64GetThreadContext(h, ctx):
            eip = u32(ctx, 184)
            log('  tid=%d eip=0x%08X %s' % (tid, eip, locate(eip)))
        k32.ResumeThread(h)
        k32.CloseHandle(h)
    time.sleep(5)
k32.CloseHandle(proc)
log('done')
