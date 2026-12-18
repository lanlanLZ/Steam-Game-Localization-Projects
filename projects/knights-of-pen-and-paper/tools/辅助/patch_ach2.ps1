param([string]$In,[string]$Out)
$null=[System.Reflection.Assembly]::LoadFrom("__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll")
$mod = [dnlib.DotNet.ModuleDefMD]::Load($In)
Write-Output ("module: " + $mod.Name)
$ach = $mod.GetTypes() | Where-Object { $_.FullName -eq "Achievement" }
if (-not $ach) { Write-Output "no Achievement type"; exit 1 }
$targets = $ach.Methods | Where-Object { $_.Name -eq "setAchievementValue" }
if (-not $targets) { Write-Output "no method"; exit 1 }
foreach ($m in $targets) {
  $b = $m.Body
  $b.Instructions.Clear(); $b.ExceptionHandlers.Clear(); $b.Variables.Clear()
  $b.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
  $b.MaxStackSize = 8
  $b.UpdateInstructionOffsets()
  Write-Output ("patched " + $m.FullName)
}
$mod.Write($Out)
Write-Output ("written " + $Out)
