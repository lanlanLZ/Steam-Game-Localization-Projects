import ctypes, ctypes.wintypes as wt, os, time, struct

k32 = ctypes.windll.kernel32
ntdll = ctypes.windll.ntdll
psapi = ctypes.windll.psapi

TH32CS_SNAPTHREAD = 0x00000004
PROCESS_VM_READ = 0x0010
PROCESS_QUERY_INFORMATION = 0x0400
THREAD_SUSPEND_RESUME = 0x0002
CONTEXT_CONTROL_INTEGER = 0x00010007

class THREADENTRY32(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ThreadID", wt.DWORD),
                ("th32OwnerProcessID", wt.DWORD), ("tpBasePri", wt.LONG), ("tpDeltaPri", wt.LONG),
                ("dwFlags", wt.DWORD)]

def find_pid(name_part):
    snap = k32.CreateToolhelp32Snapshot(0x00000002, 0)
    class PE32(ctypes.Structure):
        _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                    ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)), ("th32ModuleID", wt.DWORD),
                    ("cntThreads", wt.DWORD), ("th32ParentProcessID", wt.DWORD), ("pcPriClassBase", wt.LONG),
                    ("dwFlags", wt.DWORD), ("szExeFile", ctypes.c_char * 260)]
    pe = PE32()
    pe.dwSize = ctypes.sizeof(PE32)
    ok = k32.Process32First(snap, ctypes.byref(pe))
    while ok:
        if name_part.upper() in pe.szExeFile.decode("mbcs", "ignore").upper():
            k32.CloseHandle(snap)
            return pe.th32ProcessID
        ok = k32.Process32Next(snap, ctypes.byref(pe))
    k32.CloseHandle(snap)
    return None

def read(proc, addr, size):
    buf = ctypes.create_string_buffer(size)
    n = ctypes.c_size_t(0)
    if not k32.ReadProcessMemory(proc, ctypes.c_void_p(addr), buf, size, ctypes.byref(n)):
        return None
    return buf.raw

def u32(b, off):
    return struct.unpack_from("<I", b, off)[0]

def read_modules(proc, peb32):
    """walk 32-bit PEB ldr list -> [(base, size, name)]"""
    mods = []
    peb = read(proc, peb32, 0x200)
    if not peb:
        return mods
    ldr = u32(peb, 0x0C)
    head = ldr + 0x0C
    cur = u32(read(proc, head, 4), 0)
    for _ in range(200):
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
        cur = u32(read(proc, cur, 4), 0)
    return mods

def main():
    pid = find_pid("ASAMU-Win32-Shipping")
    if not pid:
        print("no process")
        return
    proc = k32.OpenProcess(PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, False, pid)
    peb32 = ctypes.c_void_p()
    ntdll.NtQueryInformationProcess(proc, 26, ctypes.byref(peb32), ctypes.sizeof(peb32), None)
    mods = read_modules(proc, peb32.value or 0)
    modmap = sorted(mods)
    out = [f"pid={pid} peb32=0x{(peb32.value or 0):08X} modules={len(modmap)}"]
    for base, size, name in modmap:
        out.append(f"  MOD 0x{base:08X}-0x{base+size:08X} {name}")

    snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0)
    te = THREADENTRY32()
    te.dwSize = ctypes.sizeof(THREADENTRY32)
    tids = []
    ok = k32.Thread32First(snap, ctypes.byref(te))
    while ok:
        if te.th32OwnerProcessID == pid:
            tids.append(te.th32ThreadID)
        ok = k32.Thread32Next(snap, ctypes.byref(te))
    k32.CloseHandle(snap)
    out.append(f"threads={len(tids)}")

    def locate(eip):
        for base, size, name in modmap:
            if base <= eip < base + size:
                return f"{os.path.basename(name)}+0x{eip-base:X}"
        return "?"

    for rnd in range(3):
        out.append(f"--- sample {rnd} ---")
        for tid in tids:
            h = k32.OpenThread(THREAD_SUSPEND_RESUME | 0x0008, False, tid)
            if not h:
                continue
            k32.Wow64SuspendThread(h)
            ctx = ctypes.create_string_buffer(716)
            struct.pack_into("<I", ctx, 0, CONTEXT_CONTROL_INTEGER)
            if k32.Wow64GetThreadContext(h, ctx):
                eip = u32(ctx, 184)
                esp = u32(ctx, 196)
                out.append(f"  tid={tid} eip=0x{eip:08X} {locate(eip)} esp=0x{esp:08X}")
            k32.ResumeThread(h)
            k32.CloseHandle(h)
        time.sleep(0.5)

    k32.CloseHandle(proc)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "threads.txt")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print("\n".join(out[:12]))
    print(f"...written {path}")

main()
