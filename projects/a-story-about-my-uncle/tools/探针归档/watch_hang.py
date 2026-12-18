import ctypes, ctypes.wintypes as wt, time, os

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

def proc_name(pid):
    h = kernel32.OpenProcess(0x1000, False, pid)
    if not h:
        return ""
    buf = ctypes.create_unicode_buffer(1024)
    size = wt.DWORD(1024)
    ok = kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size))
    kernel32.CloseHandle(h)
    return os.path.basename(buf.value) if ok else ""

def wtext(h):
    n = user32.GetWindowTextLengthW(h)
    if n <= 0:
        return ""
    b = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(h, b, n + 1)
    return b.value

def wclass(h):
    b = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(h, b, 256)
    return b.value

def wpid(h):
    pid = wt.DWORD()
    user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    return pid.value

def top_windows():
    rows = []
    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def cb(h, lp):
        rows.append(h)
        return True
    user32.EnumWindows(cb, 0)
    return rows

def find_game_hwnds():
    out = []
    for h in top_windows():
        p = wpid(h)
        if p and "ASAMU" in proc_name(p).upper():
            out.append(h)
    return out

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "hang_windows.txt")
open(OUT, "w", encoding="utf-8").close()

# 1) wait for game window
hwnds = []
deadline = time.time() + 900
while time.time() < deadline:
    hwnds = find_game_hwnds()
    if hwnds:
        break
    time.sleep(2)

with open(OUT, "a", encoding="utf-8") as f:
    f.write(f"found windows: {len(hwnds)}\n")
    if not hwnds:
        f.write("NO GAME WINDOW FOUND\n")

# 2) watch for 120s, dump every 5s
end = time.time() + 120
last = None
while time.time() < end:
    lines = [f"=== t+{int(time.time() - (end - 120))}s ==="]
    for h in find_game_hwnds():
        lines.append(f"TOP hwnd=0x{h:08X} class={wclass(h)!r} visible={bool(user32.IsWindowVisible(h))} enabled={bool(user32.IsWindowEnabled(h))} title={wtext(h)!r}")
        kids = []
        @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
        def cb2(c, lp):
            kids.append((wclass(c), wtext(c), bool(user32.IsWindowVisible(c))))
            return True
        user32.EnumChildWindows(h, cb2, 0)
        for cls, txt, vis in kids:
            if txt.strip():
                lines.append(f"   child class={cls!r} visible={vis} text={txt!r}")
    snap = "\n".join(lines)
    if snap != last:
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(snap + "\n")
        last = snap
    time.sleep(5)
print("done")
