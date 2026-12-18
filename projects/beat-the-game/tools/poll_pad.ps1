Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class XIP2 {
  [StructLayout(LayoutKind.Sequential)] public struct S { public uint n; public X g; }
  [StructLayout(LayoutKind.Sequential)] public struct X { public ushort b; public byte lt, rt; public short lx, ly, rx, ry; }
  [DllImport("xinput1_3.dll")] public static extern int XInputGetState(int i, out S s);
}
'@
$out = "__WORKSPACE__\padpoll.txt"
Set-Content -Path $out -Value "start $(Get-Date -Format HH:mm:ss)" -Encoding ASCII
for ($k = 0; $k -lt 80; $k++) {
  $st = New-Object XIP2+S
  $r = [XIP2]::XInputGetState(0, [ref]$st)
  $t = (Get-Date).ToString('HH:mm:ss.fff')
  if ($r -eq 0) {
    $line = "$t buttons=0x$('{0:X4}' -f $st.g.b) LX=$($st.g.lx) LY=$($st.g.ly) RX=$($st.g.rx) RY=$($st.g.ry) LT=$($st.g.lt) RT=$($st.g.rt)"
  } else {
    $line = "$t nopad r=$r"
  }
  Add-Content -Path $out -Value $line -Encoding ASCII
  Start-Sleep -Milliseconds 500
}
Add-Content -Path $out -Value "done" -Encoding ASCII
