param([int]$x,[int]$y)
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class M {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint d,UIntPtr e);
}
"@
[M]::SetCursorPos($x,$y) | Out-Null
Start-Sleep -Milliseconds 200
[M]::mouse_event(0x0002,0,0,0,[UIntPtr]::Zero)
Start-Sleep -Milliseconds 60
[M]::mouse_event(0x0004,0,0,0,[UIntPtr]::Zero)
"s clicked $x,$y"
