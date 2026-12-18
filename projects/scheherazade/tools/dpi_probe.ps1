param(
    [string]$Exe = '__STEAM_DIR__\steamapps\common\Scheherazade\Scheherazade.exe',
    [string]$OutPng = '__WORKSPACE__\shots\probe.png',
    [int]$WaitSec = 7
)

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class Probe {
    [DllImport("shcore.dll")] public static extern int GetProcessDpiAwareness(IntPtr hProcess, out int awareness);
    [DllImport("user32.dll")] public static extern IntPtr GetWindowDpiAwarenessContext(IntPtr hwnd);
    [DllImport("user32.dll")] public static extern int GetAwarenessFromDpiAwarenessContext(IntPtr ctx);
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr hwnd);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hwnd, out RECT rect);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr hwnd, out RECT rect);
    [DllImport("user32.dll")] public static extern int GetSystemMetrics(int i);
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
'@

$proc = Start-Process -FilePath $Exe -WorkingDirectory (Split-Path $Exe) -PassThru
Start-Sleep -Seconds $WaitSec
$proc.Refresh()

if ($proc.HasExited) {
    "GAME EXITED early, code=$($proc.ExitCode)"
    exit 1
}

$h = $proc.Handle
$aware = -1
[void][Probe]::GetProcessDpiAwareness($h, [ref]$aware)
"pid=$($proc.Id) process_dpi_awareness=$aware  (0=unaware 1=system 2=permonitor)"

# find main window
$proc.Refresh()
$hwnd = $proc.MainWindowHandle
if ($hwnd -eq [IntPtr]::Zero) {
    "MainWindowHandle=0, enumerating..."
    $hwnd = (Get-Process -Id $proc.Id).MainWindowHandle
}
"hwnd=$hwnd title=[$($proc.MainWindowTitle)]"
if ($hwnd -ne [IntPtr]::Zero) {
    $wr = New-Object Probe+RECT
    [void][Probe]::GetWindowRect($hwnd, [ref]$wr)
    $cr = New-Object Probe+RECT
    [void][Probe]::GetClientRect($hwnd, [ref]$cr)
    "window_rect=$($wr.Left),$($wr.Top) $($wr.Right - $wr.Left)x$($wr.Bottom - $wr.Top)"
    "client_rect=$($cr.Right - $cr.Left)x$($cr.Bottom - $cr.Top)"
    "window_dpi=$([Probe]::GetDpiForWindow($hwnd))"
    $ctx = [Probe]::GetWindowDpiAwarenessContext($hwnd)
    "window_awareness=$([Probe]::GetAwarenessFromDpiAwarenessContext($ctx))"
}

# screenshot of primary screen (this process is DPI-unaware -> virtualized coords)
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
"screen_bounds_fromthisproc=$($b.Width)x$($b.Height)"
$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
New-Item -ItemType Directory -Force -Path (Split-Path $OutPng) | Out-Null
$bmp.Save($OutPng, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"saved=$OutPng"

Stop-Process -Id $proc.Id -Force
Start-Sleep -Milliseconds 500
"killed"
