# make_pm_dbg2.ps1 —— PlayMaker 调试：FsmState.OnEnter / Fsm.SetState / Fsm.SendEventToFsmOnGameObject 三个日志
$ErrorActionPreference = 'Stop'
$dnlibPath = '__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll'
Add-Type -Path $dnlibPath
[void][System.Reflection.Assembly]::LoadFrom($dnlibPath)

$root   = '__PROJECT_ROOT__'
$src    = Join-Path $root '00_勘察\_orig\Managed\PlayMaker.dll.orig'
$outDir = Join-Path $root '00_勘察\_probe'
$out    = Join-Path $outDir 'PlayMaker.dbg2.dll'

$mod = [dnlib.DotNet.ModuleDefMD]::Load($src)
$oc  = [dnlib.DotNet.Emit.OpCodes]
$I   = [dnlib.DotNet.Emit.Instruction]

$concat2 = $null
foreach ($mr in $mod.GetMemberRefs()) {
    if ($mr.Name -eq 'Concat' -and $mr.DeclaringType.FullName -eq 'System.String' -and $mr.Signature.Params.Count -eq 2) { $concat2 = $mr; break }
}
$debugLogRef = $null
foreach ($mr in $mod.GetMemberRefs()) { if ($mr.Name -eq 'Log' -and $mr.DeclaringType.Name -eq 'Debug' -and -not $debugLogRef) { $debugLogRef = $mr } }
if (-not $debugLogRef) {
    $unityAsm = $null
    foreach ($ar in $mod.GetAssemblyRefs()) { if ($ar.Name -eq 'UnityEngine') { $unityAsm = $ar } }
    $dbgType = [dnlib.DotNet.TypeRefUser]::new($mod, [dnlib.DotNet.UTF8String]'UnityEngine', [dnlib.DotNet.UTF8String]'Debug', $unityAsm)
    $sigLog = [dnlib.DotNet.MethodSig]::CreateStatic($mod.CorLibTypes.Void, $mod.CorLibTypes.Object)
    $debugLogRef = [dnlib.DotNet.MemberRefUser]::new($mod, [dnlib.DotNet.UTF8String]'Log', $sigLog, $dbgType)
}

function Add-Prefix([object]$method, [object[]]$pre) {
    $sb = $method.Body
    $ins = $sb.Instructions
    for ($i = $pre.Count - 1; $i -ge 0; $i--) { $ins.Insert(0, $pre[$i]) }
    $sb.SimplifyBranches(); $sb.OptimizeBranches(); $sb.UpdateInstructionOffsets()
}

# 1) FsmState.OnEnter -> "[FSM] State @ Fsm"
$td = $mod.Find('HutongGames.PlayMaker.FsmState', $true)
$onEnter = $td.FindMethod('OnEnter')
$fsmField = $td.FindField('fsm')
$nameProp = $td.FindMethod('get_Name')
$fsmType = $mod.Find('HutongGames.PlayMaker.Fsm', $true)
$fsmName = $fsmType.FindMethod('get_Name')
$pre = New-Object 'System.Collections.Generic.List[dnlib.DotNet.Emit.Instruction]'
$pre.Add($I::Create($oc::Ldstr, '[FSM] '))
$pre.Add($I::Create($oc::Ldarg_0))
$pre.Add($I::Create($oc::Callvirt, [dnlib.DotNet.IMethod]$nameProp))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre.Add($I::Create($oc::Ldstr, ' @ '))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre.Add($I::Create($oc::Ldarg_0))
$pre.Add($I::Create($oc::Ldfld, [dnlib.DotNet.IField]$fsmField))
$pre.Add($I::Create($oc::Callvirt, [dnlib.DotNet.IMethod]$fsmName))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$debugLogRef))
Add-Prefix $onEnter $pre.ToArray()

# 2) Fsm.SetState(string) -> "[SETST] stateName @ Fsm"
$setState = $fsmType.FindMethod('SetState')
$pre2 = New-Object 'System.Collections.Generic.List[dnlib.DotNet.Emit.Instruction]'
$pre2.Add($I::Create($oc::Ldstr, '[SETST] '))
$pre2.Add($I::Create($oc::Ldarg_1))
$pre2.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre2.Add($I::Create($oc::Ldstr, ' @ '))
$pre2.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre2.Add($I::Create($oc::Ldarg_0))
$pre2.Add($I::Create($oc::Callvirt, [dnlib.DotNet.IMethod]$fsmName))
$pre2.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre2.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$debugLogRef))
Add-Prefix $setState $pre2.ToArray()

# 3) Fsm.SendEventToFsmOnGameObject(GameObject,string,string) -> "[SENDEV] event -> fsm"
$sendEvt = $null
foreach ($m in $fsmType.Methods) {
    if ($m.Name -eq 'SendEventToFsmOnGameObject' -and $m.Parameters.Count -eq 4 -and $m.Parameters[3].Type.FullName -eq 'System.String') { $sendEvt = $m; break }
}
if (-not $sendEvt) { throw 'SendEventToFsmOnGameObject(string) not found' }
$pre3 = New-Object 'System.Collections.Generic.List[dnlib.DotNet.Emit.Instruction]'
$pre3.Add($I::Create($oc::Ldstr, '[SENDEV] '))
$pre3.Add($I::Create($oc::Ldarg_3))
$pre3.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre3.Add($I::Create($oc::Ldstr, ' -> '))
$pre3.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre3.Add($I::Create($oc::Ldarg_2))
$pre3.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre3.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$debugLogRef))
Add-Prefix $sendEvt $pre3.ToArray()

$mod.Write($out)
Write-Host ("written: " + $out)
