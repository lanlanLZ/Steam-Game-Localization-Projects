Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class XIP {
  [StructLayout(LayoutKind.Sequential)] public struct S { public uint n; public X g; }
  [StructLayout(LayoutKind.Sequential)] public struct X { public ushort b; public byte lt, rt; public short lx, ly, rx, ry; }
  [DllImport("xinput1_3.dll")] public static extern int XInputGetState(int i, out S s);
}
'@
$out = "__PROJECT_ROOT__\00_勘察\xinput_poll.txt"
"" | Out-File -FilePath $out -Encoding utf8
for ($k = 0; $k -lt 60; $k++) {
  $st = New-Object XIP+S
  $r = [XIP]::XInputGetState(0, [ref]$st)
  $t = (Get-Date).ToString('HH:mm:ss.fff')
  if ($r -eq 0) { "$t buttons=0x$('{0:X4}' -f $st.g.b) LX=$($st.g.lx) LY=$($st.g.ly) RX=$($st.g.rx) RY=$($st.g.ry) LT=$($st.g.lt) RT=$($st.g.rt)" | Out-File -FilePath $out -Append -Encoding utf8 }
  else { "$t nopad r=$r" | Out-File -FilePath $out -Append -Encoding utf8 }
  Start-Sleep -Milliseconds 500
}
"done" | Out-File -FilePath $out -Append -Encoding utf8
