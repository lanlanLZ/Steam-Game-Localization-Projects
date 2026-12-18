Add-Type @"
using System;
using System.Runtime.InteropServices;
public class R {
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  public struct RECT { public int L,T,R,B; }
  public struct POINT { public int X,Y; }
}
"@
$p = Get-Process knightspp
$h = $p.MainWindowHandle
$r = New-Object R+RECT; [R]::GetWindowRect($h,[ref]$r) | Out-Null
$c = New-Object R+RECT; [R]::GetClientRect($h,[ref]$c) | Out-Null
$pt = New-Object R+POINT
[R]::ClientToScreen($h,[ref]$pt) | Out-Null
"rect=$($r.L),$($r.T),$($r.R),$($r.B) client=$($c.R)x$($c.B) clientOrigin=$($pt.X),$($pt.Y) dpi=$([R]::GetDpiForWindow($h))"
Add-Type -AssemblyName System.Windows.Forms
"screen=" + [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
"foreground=" + [R]::GetForegroundWindow()
