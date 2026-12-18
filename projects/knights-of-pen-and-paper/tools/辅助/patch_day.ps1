param([string]$Dll, [string]$Out)
$ErrorActionPreference = "Stop"
Add-Type -Path "__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll"
$asm = [dnlib.DotNet.ModuleDefMD]::Load($Dll)
$found = $false
foreach ($t in $asm.GetTypes()) {
  foreach ($m in $t.Methods) {
    if (-not $m.HasBody) { continue }
    $ins = $m.Body.Instructions
    $hasKey = $false
    foreach ($i in $ins) { if ($i.OpCode.Code -eq [dnlib.DotNet.Emit.Code]::Ldstr -and "$($i.Operand)" -eq "Campaign_Duration") { $hasKey = $true } }
    if (-not $hasKey) { continue }
    $spaces = @()
    for ($k=0; $k -lt $ins.Count; $k++) {
      if ($ins[$k].OpCode.Code -eq [dnlib.DotNet.Emit.Code]::Ldstr -and "$($ins[$k].Operand)" -eq " ") { $spaces += $k }
    }
    if ($spaces.Count -ge 1) {
      $idx = $spaces[$spaces.Count-1]
      $ins[$idx].Operand = " 天"
      Write-Host ("patched " + $t.FullName + "." + $m.Name + " instr " + $idx + " (spaces=" + $spaces.Count + ")")
      $found = $true
    }
  }
}
if (-not $found) { throw "pattern not found" }
$asm.Write($Out)
Write-Host ("saved " + $Out)
