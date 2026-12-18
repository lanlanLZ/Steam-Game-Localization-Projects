import ctypes, ctypes.wintypes as wt, os, time, struct

k32 = ctypes.windll.kernel32
ntdll = ctypes.windll.ntdll

TH32CS_SNAPTHREAD = 0x00000004
CONTEXT_FLAGS = 0x00010007

class THREADENTRY32(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ThreadID", wt.DWORD),
                ("th32OwnerProcessID", wt.DWORD), ("tpBasePri", wt.LONG), ("tpDeltaPri", wt.LONG),
                ("dwFlags", wt.DWORD)]

class PROCESSENTRY32(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                ("th32DefaultHeapID", ctypes.c_void_p), ("th32ModuleID", wt.DWORD),
                ("cntThreads", wt.DWORD), ("th32ParentProcessID", wt.DWORD), ("pcPriClassBase", wt.LONG),
                ("dwFlags", wt.DWORD), ("szExeFile", ctypes.c_char * 260)]

def find_pid():
    snap = k32.CreateToolhelp32Snapshot(0x00000002, 0)
    pe = PROCESSENTRY32()
    pe.dwSize = ctypes.sizeof(PROCESSENTRY32)
    pid = None
    if k32.Process32First(snap, ctypes.byref(pe)):
        while True:
            name = pe.szExeFile.decode("mbcs", "ignore").upper()
            if "ASAMU-WIN32-SHIPPING" in name:
                pid = pe.th32ProcessID
                break
            if not k32.Process32Next(snap, ctypes.byref(pe)):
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
    for _ in range(300):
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
    snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0)
    te = THREADENTRY32()
    te.dwSize = ctypes.sizeof(THREADENTRY32)
    tids = []
    if k32.Thread32First(snap, ctypes.byref(te)):
        while True:
            if te.th32OwnerProcessID == pid:
                tids.append(te.th32ThreadID)
            if not k32.Thread32Next(snap, ctypes.byref(te)):
                break
    k32.CloseHandle(snap)
    return tids

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "threads.txt")
open(OUT, "w", encoding="utf-8").close()

def log(s):
    with open(OUT, "a", encoding="utf-8") as f:
        f.write(s + "\n")

pid = None
deadline = time.time() + 900
while time.time() < deadline:
    pid = find_pid()
    if pid:
        break
    time.sleep(1)

if not pid:
    log("NO PROCESS")
    raise SystemExit

log(f"pid={pid}")
proc = k32.OpenProcess(0x0410, False, pid)
peb32 = ctypes.c_void_p()
ntdll.NtQueryInformationProcess(proc, 26, ctypes.byref(peb32), ctypes.sizeof(peb32), None)
peb_val = peb32.value or 0
mods = read_modules(proc, peb_val)
modmap = sorted(mods)
log(f"peb32=0x{peb_val:08X} modules={len(modmap)}")
for base, size, name in modmap:
    log(f"  MOD 0x{base:08X}-0x{base+size:08X} {name}")

def locate(eip):
    for base, size, name in modmap:
        if base <= eip < base + size:
            return f"{os.path.basename(name)}+0x{eip - base:X}"
    return "?"

start = time.time()
while time.time() - start < 150:
    tids = thread_ids(pid)
    if not tids:
        log("process gone")
        break
    log(f"=== t+{int(time.time() - start)}s threads={len(tids)} ===")
    for tid in tids:
        h = k32.OpenThread(0x0002 | 0x0008, False, tid)
        if not h:
            continue
        k32.Wow64SuspendThread(h)
        ctx = ctypes.create_string_buffer(716)
        struct.pack_into("<I", ctx, 0, CONTEXT_FLAGS)
        if k32.Wow64GetThreadContext(h, ctx):
            eip = u32(ctx, 184)
            esp = u32(ctx, 196)
            log(f"  tid={tid} eip=0x{eip:08X} {locate(eip)} esp=0x{esp:08X}")
        k32.ResumeThread(h)
        k32.CloseHandle(h)
    time.sleep(6)

k32.CloseHandle(proc)
log("done")
