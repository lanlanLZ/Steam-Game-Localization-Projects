Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class XIV {
  [StructLayout(LayoutKind.Sequential)] public struct S { public uint n; public X g; }
  [StructLayout(LayoutKind.Sequential)] public struct X { public ushort b; public byte lt, rt; public short lx, ly, rx, ry; }
  [DllImport("xinput9_1_0.dll")] public static extern int XInputGetState_910(int i, out S s);
}
'@
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class XI3 {
  [StructLayout(LayoutKind.Sequential)] public struct S { public uint n; public X g; }
  [StructLayout(LayoutKind.Sequential)] public struct X { public ushort b; public byte lt, rt; public short lx, ly, rx, ry; }
  [DllImport("xinput1_3.dll")] public static extern int XInputGetState(int i, out S s);
}
'@
foreach ($dll in @('xinput1_3.dll','xinput1_4.dll','xinput9_1_0.dll')) {
  try {
    switch ($dll) {
      'xinput1_3.dll' { $st = New-Object XI3+S; $r = [XI3]::XInputGetState(0, [ref]$st); $b=$st.g.b; $lx=$st.g.lx }
      'xinput1_4.dll' { $r = -999; $b='na'; $lx='na' }
      'xinput9_1_0.dll' { $st = New-Object XIV+S; $r = [XIV]::XInputGetState_910(0, [ref]$st); $b=$st.g.b; $lx=$st.g.lx }
    }
    "$dll -> ret=$r buttons=$b LX=$lx"
  } catch { "$dll -> ERR $($_.Exception.Message)" }
}
