# make_pm_dbg.ps1 —— 给 PlayMaker.dll 的 FsmState.OnEnter 加日志，打印 [FSM] 状态名 @ FSM名
$ErrorActionPreference = 'Stop'
$dnlibPath = '__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll'
Add-Type -Path $dnlibPath
[void][System.Reflection.Assembly]::LoadFrom($dnlibPath)

$root   = '__PROJECT_ROOT__'
$src    = Join-Path $root '00_勘察\_orig\Managed\PlayMaker.dll.orig'
$outDir = Join-Path $root '00_勘察\_probe'
$out    = Join-Path $outDir 'PlayMaker.dbg.dll'

$mod = [dnlib.DotNet.ModuleDefMD]::Load($src)
$oc  = [dnlib.DotNet.Emit.OpCodes]
$I   = [dnlib.DotNet.Emit.Instruction]

$td = $mod.Find('HutongGames.PlayMaker.FsmState', $true)
if (-not $td) { throw 'FsmState not found' }
$onEnter = $td.FindMethod('OnEnter')
if (-not $onEnter) { throw 'OnEnter not found' }
$fsmField = $td.FindField('fsm')
if (-not $fsmField) { throw 'fsm field not found' }
$nameProp = $td.FindMethod('get_Name')
if (-not $nameProp) { throw 'Name prop not found' }
$fsmType = $mod.Find('HutongGames.PlayMaker.Fsm', $true)
$fsmName = $fsmType.FindMethod('get_Name')
if (-not $fsmName) { throw 'Fsm.Name not found' }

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

$sb = $onEnter.Body
$ins = $sb.Instructions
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
for ($i = $pre.Count - 1; $i -ge 0; $i--) { $ins.Insert(0, $pre[$i]) }
$sb.SimplifyBranches(); $sb.OptimizeBranches(); $sb.UpdateInstructionOffsets()
$mod.Write($out)
Write-Host ("written: " + $out)
