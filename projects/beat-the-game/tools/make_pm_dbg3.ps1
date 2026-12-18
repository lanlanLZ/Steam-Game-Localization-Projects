# make_pm_dbg3.ps1 —— 追加 Fsm.Event(target, FsmEvent) 事件日志
$ErrorActionPreference = 'Stop'
$dnlibPath = '__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll'
Add-Type -Path $dnlibPath
[void][System.Reflection.Assembly]::LoadFrom($dnlibPath)
$root   = '__PROJECT_ROOT__'
$src    = Join-Path $root '00_勘察\_orig\Managed\PlayMaker.dll.orig'
$out    = Join-Path $root '00_勘察\_probe\PlayMaker.dbg3.dll'
$mod = [dnlib.DotNet.ModuleDefMD]::Load($src)
$oc  = [dnlib.DotNet.Emit.OpCodes]
$I   = [dnlib.DotNet.Emit.Instruction]
$concat2 = $null
foreach ($mr in $mod.GetMemberRefs()) {
    if ($mr.Name -eq 'Concat' -and $mr.DeclaringType.FullName -eq 'System.String' -and $mr.Signature.Params.Count -eq 2) { $concat2 = $mr; break }
}
$debugLogRef = $null
foreach ($mr in $mod.GetMemberRefs()) { if ($mr.Name -eq 'Log' -and $mr.DeclaringType.Name -eq 'Debug' -and -not $debugLogRef) { $debugLogRef = $mr } }
$fsmType = $mod.Find('HutongGames.PlayMaker.Fsm', $true)
$fsmName = $fsmType.FindMethod('get_Name')
$evtType = $mod.Find('HutongGames.PlayMaker.FsmEvent', $true)
$evtName = $evtType.FindMethod('get_Name')
$evtEvent = $null
foreach ($m in $fsmType.Methods) {
    if ($m.Name -eq 'Event' -and $m.Parameters.Count -eq 3 -and $m.Parameters[2].Type.FullName -eq 'HutongGames.PlayMaker.FsmEvent') { $evtEvent = $m; break }
}
if (-not $evtEvent) { throw 'Event(FsmEventTarget, FsmEvent) not found' }
$sb = $evtEvent.Body
$ins = $sb.Instructions
$skip = $I::Create($oc::Nop)
$pre = New-Object 'System.Collections.Generic.List[dnlib.DotNet.Emit.Instruction]'
$pre.Add($I::Create($oc::Ldarg_2))
$pre.Add($I::Create($oc::Brfalse, $skip))
$pre.Add($I::Create($oc::Ldstr, '[EVTX] '))
$pre.Add($I::Create($oc::Ldarg_2))
$pre.Add($I::Create($oc::Callvirt, [dnlib.DotNet.IMethod]$evtName))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre.Add($I::Create($oc::Ldstr, ' @ '))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre.Add($I::Create($oc::Ldarg_0))
$pre.Add($I::Create($oc::Callvirt, [dnlib.DotNet.IMethod]$fsmName))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$debugLogRef))
$pre.Add($skip)
for ($i = $pre.Count - 1; $i -ge 0; $i--) { $ins.Insert(0, $pre[$i]) }
$sb.SimplifyBranches(); $sb.OptimizeBranches(); $sb.UpdateInstructionOffsets()
$mod.Write($out)
Write-Host ("written: " + $out)
