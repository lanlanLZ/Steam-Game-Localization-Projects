import ctypes, ctypes.wintypes as wt, os, time, struct, sys

k32 = ctypes.windll.kernel32
ntdll = ctypes.windll.ntdll

class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wt.DWORD),
                ("cntThreads", wt.DWORD), ("th32ParentProcessID", wt.DWORD),
                ("pcPriClassBase", wt.LONG), ("dwFlags", wt.DWORD),
                ("szExeFile", ctypes.c_wchar * 260)]

class THREADENTRY32(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ThreadID", wt.DWORD),
                ("th32OwnerProcessID", wt.DWORD), ("tpBasePri", wt.LONG), ("tpDeltaPri", wt.LONG),
                ("dwFlags", wt.DWORD)]

def find_pid():
    snap = k32.CreateToolhelp32Snapshot(0x00000002, 0)
    pe = PROCESSENTRY32W()
    pe.dwSize = ctypes.sizeof(PROCESSENTRY32W)
    pid = None
    if k32.Process32FirstW(snap, ctypes.byref(pe)):
        while True:
            if "ASAMU-WIN32-SHIPPING" in pe.szExeFile.upper():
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

def u32(b, off):
    return struct.unpack_from("<I", b, off)[0]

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
        nlen = struct.unpack_from("<H", ent, 0x24)[0]
        nptr = u32(ent, 0x28)
        name = ""
        if nptr and nlen:
            raw = read(proc, nptr, min(nlen, 520))
            if raw:
                name = raw.decode("utf-16-le", "ignore")
        mods.append((base, size, name))
        b = read(proc, cur, 4)
        if not b:
            break
        cur = u32(b, 0)
    return mods

def thread_ids(pid):
    snap = k32.CreateToolhelp32Snapshot(0x00000004, 0)
    te = THREADENTRY32()
    te.dwSize = ctypes.sizeof(THREADENTRY32)
    out = []
    if k32.Thread32First(snap, ctypes.byref(te)):
        while True:
            if te.th32OwnerProcessID == pid:
                out.append(te.th32ThreadID)
            if not k32.Thread32Next(snap, ctypes.byref(te)):
                break
    k32.CloseHandle(snap)
    return out

pid = find_pid()
if not pid:
    print("no process")
    raise SystemExit
proc = k32.OpenProcess(0x0410, False, pid)
peb32 = ctypes.c_void_p()
ntdll.NtQueryInformationProcess(proc, 26, ctypes.byref(peb32), ctypes.sizeof(peb32), None)
mods = read_modules(proc, peb32.value or 0)
modmap = sorted(mods)
print(f"pid={pid} modules={len(modmap)}")
names = {base: os.path.basename(name) for base, size, name in modmap}

def locate(eip):
    for base, size, name in modmap:
        if base <= eip < base + size:
            return f"{os.path.basename(name)}+0x{eip - base:X}"
    return "?"

for rnd in range(4):
    tids = thread_ids(pid)
    print(f"--- sample {rnd}: threads={len(tids)}")
    for tid in tids:
        h = k32.OpenThread(0x0002 | 0x0008, False, tid)
        if not h:
            continue
        k32.Wow64SuspendThread(h)
        ctx = ctypes.create_string_buffer(716)
        struct.pack_into("<I", ctx, 0, 0x00010007)
        if k32.Wow64GetThreadContext(h, ctx):
            eip = u32(ctx, 184)
            esp = u32(ctx, 196)
            print(f"  tid={tid} eip=0x{eip:08X} {locate(eip)} esp=0x{esp:08X}")
        k32.ResumeThread(h)
        k32.CloseHandle(h)
    time.sleep(0.4)
k32.CloseHandle(proc)
