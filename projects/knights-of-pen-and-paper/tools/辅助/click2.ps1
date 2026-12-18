param([int]$x,[int]$y)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
  [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint d,UIntPtr e);
  [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(POINT p);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, System.Text.StringBuilder s, int n);
  public struct POINT { public int X; public int Y; }
}
"@
$p = Get-Process knightspp -ErrorAction SilentlyContinue
if(-not $p){ "no process"; exit }
$h = $p.MainWindowHandle
[W]::ShowWindow($h,9) | Out-Null
[W]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 600
[W]::SetCursorPos($x,$y) | Out-Null
Start-Sleep -Milliseconds 300
$pt = New-Object W+POINT
[W]::GetCursorPos([ref]$pt) | Out-Null
$under = [W]::WindowFromPoint($pt)
$sb = New-Object System.Text.StringBuilder 256
[W]::GetWindowText($under,$sb,256) | Out-Null
"cursor=$($pt.X),$($pt.Y) under=$($sb.ToString())"
[W]::mouse_event(0x0002,0,0,0,[UIntPtr]::Zero)
Start-Sleep -Milliseconds 80
[W]::mouse_event(0x0004,0,0,0,[UIntPtr]::Zero)
"clicked"
