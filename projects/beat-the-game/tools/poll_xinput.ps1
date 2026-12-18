Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class XI2 {
  [StructLayout(LayoutKind.Sequential)] public struct S { public uint n; public X g; }
  [StructLayout(LayoutKind.Sequential)] public struct X { public ushort b; public byte lt, rt; public short lx, ly, rx, ry; }
  [DllImport("xinput1_4.dll")] public static extern int XInputGetState(int i, out S s);
}
'@
for ($k = 0; $k -lt 10; $k++) {
  $st = New-Object XI2+S
  $r = [XI2]::XInputGetState(0, [ref]$st)
  $t = (Get-Date).ToString('HH:mm:ss')
  if ($r -eq 0) { "$t buttons=$($st.g.b) LX=$($st.g.lx) LY=$($st.g.ly) RX=$($st.g.rx) RY=$($st.g.ry) LT=$($st.g.lt) RT=$($st.g.rt)" }
  else { "$t no pad r=$r" }
  Start-Sleep -Milliseconds 600
}
