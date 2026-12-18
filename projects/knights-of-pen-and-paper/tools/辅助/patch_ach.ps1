param([string]$In,[string]$Out)
Add-Type -Path "__TOOLS_DIR__\06_dotnet\dnlib\lib\net45\dnlib.dll"
$mod = [dnlib.DotNet.ModuleDefMD]::Load($In)
$target = $null
foreach ($t in $mod.GetTypes()) {
  if ($t.Name -eq "Achievement") {
    foreach ($m in $t.Methods) {
      if ($m.Name -eq "setAchievementValue") { $target = $m }
    }
  }
}
if ($null -eq $target) { Write-Output "method not found"; exit 1 }
$body = $target.Body
$body.Instructions.Clear()
$body.ExceptionHandlers.Clear()
$body.Variables.Clear()
$body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
$body.MaxStackSize = 8
$body.UpdateInstructionOffsets()
$mod.Write($Out)
Write-Output ("patched " + $target.FullName + " -> " + $Out)
