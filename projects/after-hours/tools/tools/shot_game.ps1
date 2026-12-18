param([string]$Out = "__WORKSPACE__\shot_game.png", [int]$WaitSec = 20)

Add-Type -AssemblyName System.Windows.Forms, System.Drawing

function Get-GameWindow {
    Get-Process -Name "After Hours" -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
}

# bring window to front
$p = Get-GameWindow
if ($p) {
    Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
}
"@
    [Win]::ShowWindow($p.MainWindowHandle, 9) | Out-Null
    [Win]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
}

Start-Sleep -Seconds $WaitSec

$p = Get-GameWindow
if ($p) {
    [Win]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
    Start-Sleep -Milliseconds 400
}

$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
Write-Output ("saved {0} alive={1} title={2}" -f $Out, [bool]$p, $(if ($p) { $p.MainWindowTitle } else { "none" }))
