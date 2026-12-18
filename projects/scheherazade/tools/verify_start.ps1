param(
    [string]$OutPng = '__WORKSPACE__\shots\after.png',
    [int]$GameWaitSec = 90
)

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class P2 {
    [DllImport("shcore.dll")] public static extern int GetProcessDpiAwareness(IntPtr hProcess, out int awareness);
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr hwnd);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hwnd, out RECT rect);
    [DllImport("user32.dll")] public static extern int GetSystemMetrics(int i);
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
'@

$steam = Get-Process -Name steam -ErrorAction SilentlyContinue
if (-not $steam) {
    "starting steam..."
    Start-Process -FilePath '__STEAM_DIR__\steam.exe'
    for ($i = 0; $i -lt 60; $i++) {
        Start-Sleep -Seconds 2
        if (Get-Process -Name steam -ErrorAction SilentlyContinue) { break }
    }
}
"steam running: " + [bool](Get-Process -Name steam -ErrorAction SilentlyContinue)

"launching game via steam rungameid"
Start-Process 'steam://rungameid/334850'

$proc = $null
for ($i = 0; $i -lt ($GameWaitSec / 2); $i++) {
    Start-Sleep -Seconds 2
    $proc = Get-Process -Name Scheherazade -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($proc) { break }
}
if (-not $proc) { "GAME DID NOT START"; exit 1 }

"game pid=$($proc.Id)"
Start-Sleep -Seconds 8
$proc.Refresh()
if ($proc.HasExited) { "game exited"; exit 1 }

$aware = -1
[void][P2]::GetProcessDpiAwareness($proc.Handle, [ref]$aware)
"process_dpi_awareness=$aware (0=unaware 1=system 2=permonitor)"
"main_title=[$($proc.MainWindowTitle)] hwnd=$($proc.MainWindowHandle)"
if ($proc.MainWindowHandle -ne [IntPtr]::Zero) {
    $wr = New-Object P2+RECT
    [void][P2]::GetWindowRect($proc.MainWindowHandle, [ref]$wr)
    "window_rect=$($wr.Left),$($wr.Top) $($wr.Right-$wr.Left)x$($wr.Bottom-$wr.Top)"
    "window_dpi=$([P2]::GetDpiForWindow($proc.MainWindowHandle))"
}

$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
"screen_from_pwsh=$($b.Width)x$($b.Height)"
$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
New-Item -ItemType Directory -Force -Path (Split-Path $OutPng) | Out-Null
$bmp.Save($OutPng, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"saved=$OutPng"

Stop-Process -Id $proc.Id -Force
"killed game"
