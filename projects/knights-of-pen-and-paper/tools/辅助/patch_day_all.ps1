param([string]$Dll, [string]$Out)
$ErrorActionPreference = "Stop"
Add-Type -Path "__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll"
$asm = [dnlib.DotNet.ModuleDefMD]::Load($Dll)
$cjk = [string]([char]0x5929)   # tian
$dayFull = " $cjk"
$hits = New-Object System.Collections.ArrayList
foreach ($t in $asm.GetTypes()) {
  foreach ($m in $t.Methods) {
    if (-not $m.HasBody) { continue }
    $ins = $m.Body.Instructions
    for ($k=0; $k -lt $ins.Count; $k++) {
      if ($ins[$k].OpCode.Code -ne [dnlib.DotNet.Emit.Code]::Ldstr) { continue }
      $s = [string]$ins[$k].Operand
      if ($s -ceq " days") { $ins[$k].Operand = $dayFull; [void]$hits.Add(("{0}.{1} days" -f $t.FullName, $m.Name)) }
      elseif ($s -ceq " day") { $ins[$k].Operand = $dayFull; [void]$hits.Add(("{0}.{1} day" -f $t.FullName, $m.Name)) }
    }
    $hasKey = $false
    foreach ($i in $ins) { if ($i.OpCode.Code -eq [dnlib.DotNet.Emit.Code]::Ldstr -and [string]$i.Operand -eq "Campaign_Duration") { $hasKey = $true } }
    if ($hasKey) {
      $spaces = New-Object System.Collections.ArrayList
      for ($k=0; $k -lt $ins.Count; $k++) { if ($ins[$k].OpCode.Code -eq [dnlib.DotNet.Emit.Code]::Ldstr -and [string]$ins[$k].Operand -eq " ") { [void]$spaces.Add($k) } }
      if ($spaces.Count -ge 1) {
        $idx = $spaces[$spaces.Count-1]
        $ins[$idx].Operand = $dayFull
        [void]$hits.Add(("{0}.{1} topbar instr {2}" -f $t.FullName, $m.Name, $idx))
      }
    }
  }
}
if ($hits.Count -eq 0) { throw "no pattern found" }
foreach ($h in $hits) { Write-Host ("patched " + $h) }
$asm.Write($Out)
Write-Host ("saved " + $Out)
