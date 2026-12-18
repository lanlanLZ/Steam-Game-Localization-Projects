Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
}
"@
$p = Get-Process beat -ErrorAction SilentlyContinue
if (-not $p) { Write-Output "no beat process"; exit 1 }
$h = $p.MainWindowHandle
Write-Output ("hwnd=" + $h + " title=" + $p.MainWindowTitle)
if ($h -ne 0) {
  if ([W]::IsIconic($h)) { [W]::ShowWindow($h, 9) | Out-Null }
  [W]::ShowWindow($h, 5) | Out-Null
  [W]::SetForegroundWindow($h) | Out-Null
}
