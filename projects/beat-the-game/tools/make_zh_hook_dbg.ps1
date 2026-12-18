# make_zh_hook.ps1 —— 往 UnityEngine.UI.dll 里加中文查表器，并让 Text.set_text 先翻译再赋值
#   输入: 00_勘察\_orig\UnityEngine.UI.dll.orig  +  03_译表\正式\zh_ui_map.tsv
#   输出: 00_勘察\_probe\UnityEngine.UI.zh.dll
$ErrorActionPreference = 'Stop'
$dnlibPath = '__TOOLS_DIR__\06_dotnet\dnlib\netstandard2.0.dll'
Add-Type -Path $dnlibPath
[void][System.Reflection.Assembly]::LoadFrom($dnlibPath)

$root   = '__PROJECT_ROOT__'
$src    = Join-Path $root '00_勘察\_orig\UnityEngine.UI.dll.orig'
$tsv    = Join-Path $root '03_译表\正式\zh_ui_map.tsv'
$outDir = Join-Path $root '00_勘察\_probe'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$out    = Join-Path $outDir 'UnityEngine.UI.zhdbg.dll'

$map = New-Object System.Collections.Generic.List[object]
foreach ($line in [System.IO.File]::ReadAllLines($tsv, [System.Text.Encoding]::UTF8)) {
    if ($line.Length -lt 3) { continue }
    $p = $line.IndexOf("`t")
    if ($p -lt 1) { continue }
    $en = $line.Substring(0, $p); $zh = $line.Substring($p + 1)
    if ($en -eq 'en' -and $zh -eq 'zh') { continue }
    $map.Add([pscustomobject]@{ En = $en; Zh = $zh })
}
# 有些运行时字符串带结尾换行（如 "Sound Scanner:\n"），自动补一份带 "\n" 的变体
$seen = New-Object 'System.Collections.Generic.HashSet[string]'
foreach ($e in $map) { [void]$seen.Add($e.En) }
$extra = New-Object System.Collections.Generic.List[object]
foreach ($e in $map) {
    if ($e.Zh.EndsWith("`n")) { continue }
    $k = $e.En + "`n"
    if ($seen.Add($k)) { $extra.Add([pscustomobject]@{ En = $k; Zh = $e.Zh + "`n" }) }
}
$map.AddRange($extra)
Write-Host ("map entries: " + $map.Count)

$mod = [dnlib.DotNet.ModuleDefMD]::Load($src)
$oc  = [dnlib.DotNet.Emit.OpCodes]
$I   = [dnlib.DotNet.Emit.Instruction]
$str = $mod.CorLibTypes.String

# ---------- 1) 新增类型 TextZh / 方法 Translate(string) ----------
$tAttrs = [dnlib.DotNet.TypeAttributes]::Public -bor [dnlib.DotNet.TypeAttributes]::Abstract -bor `
          [dnlib.DotNet.TypeAttributes]::Sealed -bor [dnlib.DotNet.TypeAttributes]::BeforeFieldInit
$td = [dnlib.DotNet.TypeDefUser]::new([dnlib.DotNet.UTF8String]'UnityEngine.UI', [dnlib.DotNet.UTF8String]'TextZh', $mod.CorLibTypes.Object.TypeDefOrRef)
$td.Attributes = $tAttrs
$mod.Types.Add($td)

$sig    = [dnlib.DotNet.MethodSig]::CreateStatic($str, $str)
$mAttrs = [dnlib.DotNet.MethodAttributes]::Public -bor [dnlib.DotNet.MethodAttributes]::Static -bor `
          [dnlib.DotNet.MethodAttributes]::HideBySig
$impl   = [dnlib.DotNet.MethodImplAttributes]::IL -bor [dnlib.DotNet.MethodImplAttributes]::Managed
$meth   = [dnlib.DotNet.MethodDefUser]::new('Translate', $sig, $impl, $mAttrs)
$td.Methods.Add($meth)

$body = [dnlib.DotNet.Emit.CilBody]::new()
$body.MaxStack = 2
$meth.Body = $body
$ins = $body.Instructions

# string::op_Equality(string,string) —— 若模块里已有引用则复用
$opEq = $null
foreach ($mr in $mod.GetMemberRefs()) {
    if ($mr.Name -eq 'op_Equality' -and $mr.DeclaringType.FullName -eq 'System.String' -and
        $mr.MethodSig -and $mr.MethodSig.Params.Count -eq 2) { $opEq = $mr; break }
}
if (-not $opEq) {
    $msig = [dnlib.DotNet.MethodSig]::CreateStatic($mod.CorLibTypes.Boolean, $str, $str)
    $opEq = [dnlib.DotNet.MemberRefUser]::new($mod, [dnlib.DotNet.UTF8String]'op_Equality', $msig, $str.TypeDefOrRef)
}

foreach ($e in $map) {
    $next = $I::Create($oc::Nop)
    $ins.Add($I::Create($oc::Ldarg_0))
    $ins.Add($I::Create($oc::Ldstr, [string]$e.En))
    $ins.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$opEq))
    $ins.Add($I::Create($oc::Brfalse, $next))
    $ins.Add($I::Create($oc::Ldstr, [string]$e.Zh))
    $ins.Add($I::Create($oc::Ret))
    $ins.Add($next)
}
$ins.Add($I::Create($oc::Ldarg_0))
$ins.Add($I::Create($oc::Ret))

# ---------- 2) 让 Text.set_text 先翻译 ----------
$t = $mod.Find('UnityEngine.UI.Text', $true)
if (-not $t) { throw 'Text type not found' }
$setter = $t.FindMethod('set_text')
if (-not $setter) { throw 'set_text not found' }
$sb = $setter.Body
$sins = $sb.Instructions
# 在方法开头插入: value = TextZh.Translate(value)
$transRef = [dnlib.DotNet.MemberRefUser]::new($mod, [dnlib.DotNet.UTF8String]'Translate', $sig,
                                             [dnlib.DotNet.ITypeDefOrRef]$td)
$sins.Insert(0, $I::Create($oc::Ldarg_1))
$sins.Insert(1, $I::Create($oc::Call, [dnlib.DotNet.IMethod]$transRef))
$sins.Insert(2, $I::Create($oc::Starg, $setter.Parameters[1]))

# ---- 调试日志：翻译前/后的值 ----
$strT = $mod.CorLibTypes.String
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
$pre = New-Object 'System.Collections.Generic.List[dnlib.DotNet.Emit.Instruction]'
$pre.Add($I::Create($oc::Ldstr, '[TZIN] '))
$pre.Add($I::Create($oc::Ldarg_1))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$pre.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$debugLogRef))
$post = New-Object 'System.Collections.Generic.List[dnlib.DotNet.Emit.Instruction]'
$post.Add($I::Create($oc::Ldstr, '[TZOUT] '))
$post.Add($I::Create($oc::Ldarg_1))
$post.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$concat2))
$post.Add($I::Create($oc::Call, [dnlib.DotNet.IMethod]$debugLogRef))
for ($i = $post.Count - 1; $i -ge 0; $i--) { $sins.Insert(3, $post[$i]) }
for ($i = $pre.Count - 1; $i -ge 0; $i--) { $sins.Insert(0, $pre[$i]) }
$sb.SimplifyBranches()
$sb.OptimizeBranches()
$sb.UpdateInstructionOffsets()

$mod.Write($out)
$mod.Dispose()
Write-Host ("written: " + $out + " size=" + (Get-Item $out).Length)
