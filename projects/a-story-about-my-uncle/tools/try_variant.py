"""Install a Startup_LOC_INT variant, launch the game, and report whether it boots.

    python try_variant.py <variant|path> [--keep]

Verdict: BOOT (splash window closed, main window titled normally) or HANG.
"""
import ctypes
import ctypes.wintypes as wt
import os
import shutil
import subprocess
import sys
import time

ROOT = r'__PROJECT_ROOT__'
WORK = os.path.join(ROOT, 'work')
GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC'
EXEDIR = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\Binaries\Win32'
EXE = os.path.join(EXEDIR, 'ASAMU-Win32-Shipping.exe')
TARGET = os.path.join(GAME, os.environ.get('AS_PKG', 'Startup_LOC_INT.upk'))

user32 = ctypes.WinDLL('user32', use_last_error=True)
GetWindowTextW = user32.GetWindowTextW
GetClassNameW = user32.GetClassNameW
GetWindowThreadProcessId = user32.GetWindowThreadProcessId
EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
IsWindowVisible = user32.IsWindowVisible


def windows(pid):
    out = []

    def cb(hwnd, _):
        p = wt.DWORD()
        GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == pid:
            ln = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(ln + 2)
            GetWindowTextW(hwnd, buf, ln + 2)
            cls = ctypes.create_unicode_buffer(256)
            GetClassNameW(hwnd, cls, 256)
            out.append((buf.value, cls.value, bool(IsWindowVisible(hwnd))))
        return True

    user32.EnumWindows(EnumWindowsProc(cb), 0)
    return out


def cpu_of(pid):
    class FILETIME(ctypes.Structure):
        _fields_ = [('lo', wt.DWORD), ('hi', wt.DWORD)]
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not h:
        return None
    k, u = FILETIME(), FILETIME()
    ok = ctypes.windll.kernel32.GetProcessTimes(h, ctypes.byref(FILETIME()), ctypes.byref(FILETIME()),
                                               ctypes.byref(k), ctypes.byref(u))
    ctypes.windll.kernel32.CloseHandle(h)
    if not ok:
        return None
    return ((k.hi << 32 | k.lo) + (u.hi << 32 | u.lo)) / 1e7


def main():
    arg = sys.argv[1]
    keep = '--keep' in sys.argv
    src = arg if os.path.exists(arg) else os.path.join(WORK, 'Startup_LOC_INT_%s.upk' % arg)
    shutil.copy2(src, TARGET)
    print('installed', os.path.basename(src), os.path.getsize(src))
    proc = subprocess.Popen([EXE], cwd=EXEDIR)
    print('pid', proc.pid)
    t0 = time.time()
    verdict = 'TIMEOUT'
    last = None
    while time.time() - t0 < 75:
        time.sleep(2)
        if proc.poll() is not None:
            verdict = 'EXITED code=%s' % proc.returncode
            break
        wins = windows(proc.pid)
        splash = any(c == 'SplashScreenClass' for _, c, _ in wins)
        if not splash and wins:
            verdict = 'BOOT after %.0fs' % (time.time() - t0)
            last = wins
            break
        last = wins
    c0 = cpu_of(proc.pid)
    print('windows:', last)
    time.sleep(3)
    c1 = cpu_of(proc.pid)
    if c0 is not None and c1 is not None:
        print('cpu%% last 3s: %.0f' % ((c1 - c0) / 3 * 100))
    print('VERDICT', verdict)
    if not keep:
        proc.kill()
    else:
        print('left running pid', proc.pid)


if __name__ == '__main__':
    main()
