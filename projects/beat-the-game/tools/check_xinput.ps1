Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class XI {
  [StructLayout(LayoutKind.Sequential)] public struct S { public uint dwPacketNumber; public X g; }
  [StructLayout(LayoutKind.Sequential)] public struct X { public ushort wButtons; public byte bLT, bRT; public short sLX, sLY, sRX, sRY; }
  [DllImport("xinput1_4.dll")] public static extern int XInputGetState(int idx, out S st);
  [DllImport("xinput9_1_0.dll")] public static extern int XInputGetState2(int idx, out S st);
}
'@
$found = 0
for ($i = 0; $i -lt 4; $i++) {
  $st = New-Object XI+S
  $r = [XI]::XInputGetState($i, [ref]$st)
  if ($r -eq 0) {
    $found++
    "XInput slot $i : CONNECTED  buttons=$($st.g.wButtons) LX=$($st.g.sLX) LY=$($st.g.sLY) RX=$($st.g.sRX) RY=$($st.g.sRY) LT=$($st.g.bLT) RT=$($st.g.bRT)"
  } else {
    "XInput slot $i : code $r"
  }
}
"connected_xinput_pads=$found"
