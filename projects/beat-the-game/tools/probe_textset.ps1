# probe_textset.ps1 —— 给 UnityEngine.UI.Text::set_text 插一个 Debug.Log 探针
# 输出：__LOCAL_PATH__
$ErrorActionPreference = 'Stop'
Add-Type -Path '__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll'

$dnlib = [System.Reflection.Assembly]::LoadFrom('__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll')
$srcDll = '__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data\Managed\UnityEngine.UI.dll'
$outDir = '__PROJECT_ROOT__\00_勘察\_probe'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$outDll = Join-Path $outDir 'UnityEngine.UI.probe.dll'

$mod = [dnlib.DotNet.ModuleDefMD]::Load($srcDll)
$uiText = $mod.Find('UnityEngine.UI.Text', $true)
if (-not $uiText) { throw 'Text type not found' }
$setText = $uiText.FindMethod('set_text')
if (-not $setText) { throw 'set_text not found' }
$body = $setText.Body
Write-Host ("IL instr count: " + $body.Instructions.Count)

# 找已有引用
$gameObjectRef = $null; $nameRef = $null; $debugLogRef = $null; $concatRef = $null
foreach ($mr in $mod.GetMemberRefs()) {
    if ($mr.Name -eq 'get_gameObject' -and $mr.Signature.ToString() -like '*GameObject*' -and -not $gameObjectRef) { $gameObjectRef = $mr }
    if ($mr.Name -eq 'get_name' -and $mr.Signature.ToString() -like '*String*' -and -not $nameRef) { $nameRef = $mr }
    if ($mr.Name -eq 'Log' -and $mr.DeclaringType.Name -eq 'Debug' -and -not $debugLogRef) { $debugLogRef = $mr }
}
$strTypeRef = $mod.CorLibTypes.String
foreach ($mr in $mod.GetMemberRefs()) {
    if ($mr.Name -eq 'Concat' -and $mr.DeclaringType.FullName -eq 'System.String') { $concatRef = $mr }
}
Write-Host ("refs: gameObject=" + [bool]$gameObjectRef + " name=" + [bool]$nameRef + " debugLog=" + [bool]$debugLogRef + " concat=" + [bool]$concatRef)

if (-not $concatRef) {
    $sig = [dnlib.DotNet.MethodSig]::CreateStatic($strTypeRef, $strTypeRef, $strTypeRef)
    $declType = $strTypeRef.TypeDefOrRef
    $concatRef = New-Object dnlib.DotNet.MemberRef($declType, 'Concat', $sig)
}
if (-not $debugLogRef) {
    $unityAsm = $null
    foreach ($ar in $mod.GetAssemblyRefs()) { if ($ar.Name -eq 'UnityEngine') { $unityAsm = $ar } }
    if (-not $unityAsm) { throw 'UnityEngine assembly ref not found' }
    $dbgType = [dnlib.DotNet.TypeRefUser]::new($mod, [dnlib.DotNet.UTF8String]'UnityEngine', [dnlib.DotNet.UTF8String]'Debug', $unityAsm)
    $objSig = $mod.CorLibTypes.Object
    $voidSig = $mod.CorLibTypes.Void
    $sig = [dnlib.DotNet.MethodSig]::CreateStatic($voidSig, $objSig)
    $debugLogRef = [dnlib.DotNet.MemberRefUser]::new($mod, [dnlib.DotNet.UTF8String]'Log', $sig, $dbgType)
}

# 构造探针指令：Debug.Log("[TEXTSET] " + value + " @ " + owner.name)
$concat2 = $null
foreach ($mr in $mod.GetMemberRefs()) {
    if ($mr.Name -eq 'Concat' -and $mr.DeclaringType.FullName -eq 'System.String' -and $mr.Signature.Params.Count -eq 2) { $concat2 = $mr; break }
}
if (-not $concat2) {
    $sig = [dnlib.DotNet.MethodSig]::CreateStatic($strTypeRef, $strTypeRef, $strTypeRef)
    $concat2 = New-Object dnlib.DotNet.MemberRef($strTypeRef.TypeDefOrRef, 'Concat', $sig)
}

$ins = $body.Instructions
$oc = [dnlib.DotNet.Emit.OpCodes]
$I = [dnlib.DotNet.Emit.Instruction]
$probe = New-Object 'System.Collections.Generic.List[dnlib.DotNet.Emit.Instruction]'
$probe.Add($I::Create($oc::Ldstr, '[TEXTSET] '))
$probe.Add($I::Create($oc::Ldarg_1))
$probe.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
if ($gameObjectRef -and $nameRef) {
    $probe.Add($I::Create($oc::Ldstr, ' @ '))
    $probe.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
    $probe.Add($I::Create($oc::Ldarg_0))
    $probe.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$gameObjectRef))
    $probe.Add($I::Create($oc::Callvirt, [dnlib.DotNet.IMethod]$nameRef))
    $probe.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
}
$probe.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$debugLogRef))

# 在每条 ret 之前插入探针
$rets = @($ins | Where-Object { $_.OpCode.Name -eq 'ret' })
Write-Host ("ret count: " + $rets.Count)
if ($rets.Count -eq 0) { throw 'no ret found in set_text' }
foreach ($r in $rets) {
    $idx = $ins.IndexOf($r)
    $j = 0
    foreach ($p in $probe) { $ins.Insert($idx + $j, $p); $j++ }
}
$body.SimplifyBranches()
$body.OptimizeBranches()
$body.UpdateInstructionOffsets()

$mod.Write($outDll)
$mod.Dispose()
Write-Host ("written: " + $outDll + " size=" + (Get-Item $outDll).Length)
