"""Launch the game and dump every top-level window, including hidden dialogs."""
import ctypes
import ctypes.wintypes as wt
import subprocess
import sys
import time

EXE = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\Binaries\Win32\ASAMU-Win32-Shipping.exe'
WORK = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\Binaries\Win32'

user32 = ctypes.WinDLL('user32', use_last_error=True)
EnumWindows = user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
GetWindowTextW = user32.GetWindowTextW
GetClassNameW = user32.GetClassNameW
IsWindowVisible = user32.IsWindowVisible
GetWindowTextLengthW = user32.GetWindowTextLengthW
GetWindowThreadProcessId = user32.GetWindowThreadProcessId
SendMessageW = user32.SendMessageW
EnumChildWindows = user32.EnumChildWindows

proc = subprocess.Popen([EXE], cwd=WORK)
print('pid', proc.pid)
time.sleep(int(sys.argv[1]) if len(sys.argv) > 1 else 25)
print('poll', proc.poll())

target = proc.pid
found = []


def dump(hwnd, depth=0):
    ln = GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(ln + 2)
    GetWindowTextW(hwnd, buf, ln + 2)
    cls = ctypes.create_unicode_buffer(256)
    GetClassNameW(hwnd, cls, 256)
    print('%s%s [%s] visible=%d' % ('  ' * depth, buf.value, cls.value, IsWindowVisible(hwnd)))


def cb(hwnd, _):
    pid = wt.DWORD()
    GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value == target:
        dump(hwnd)
        EnumChildWindows(hwnd, EnumWindowsProc(lambda h, _l: (dump(h, 1), True)[1]), 0)
    return True


EnumWindows(EnumWindowsProc(cb), 0)
proc.kill()
print('killed')
