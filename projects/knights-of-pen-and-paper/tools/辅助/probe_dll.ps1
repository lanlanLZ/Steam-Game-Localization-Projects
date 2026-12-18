Add-Type -Path "__TOOLS_DIR__\06_dotnet\dnlib\lib\net45\dnlib.dll"
try {
  $mod = [dnlib.DotNet.ModuleDefMD]::Load("__USER_HOME__\Downloads\patch\knightspp_Data\Managed\Assembly-CSharp.dll")
  Write-Output ("module: " + $mod.Name)
  $types = @($mod.GetTypes())
  Write-Output ("types: " + $types.Count)
  $hits = $types | Where-Object { $_.Name -like "*Achievement*" }
  foreach ($h in $hits) { Write-Output ("type: " + $h.FullName) }
  $ach = $types | Where-Object { $_.FullName -eq "Achievement" }
  if ($ach) { foreach ($m in $ach.Methods) { Write-Output ("  method: " + $m.Name) } }
} catch { Write-Output ("ERR: " + $_.Exception.Message) }
