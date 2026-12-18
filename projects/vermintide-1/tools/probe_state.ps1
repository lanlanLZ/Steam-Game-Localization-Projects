# Vermintide 注入链路探针 —— 状态检查 / 清理
# 用法:
#   .\probe_state.ps1 -Check     # 列出游戏进程已加载的图形/输入相关模块及完整路径
#   .\probe_state.ps1 -Remove    # 删除 binaries\d3d11.dll 探针文件，还原环境
# 说明: 探针文件是与 __LOCAL_PATH__ 逐字节相同的副本，
#       本身不改变行为；存在时若被游戏加载，说明"游戏目录同名 DLL 优先"成立。

param(
    [switch]$Check,
    [switch]$Remove
)

$ErrorActionPreference = 'Stop'
$Game = '__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide'
$Probe = Join-Path $Game 'binaries\d3d11.dll'

function Show-Modules {
    $procs = Get-Process -Name 'vermintide*' -ErrorAction SilentlyContinue
    if (-not $procs) {
        Write-Host '未发现运行中的 vermintide 进程。' -ForegroundColor Yellow
        $all = Get-Process | Where-Object { $_.ProcessName -match 'vermintide|Vermintide' }
        if ($all) { $all | Select-Object Id, ProcessName | Format-Table -AutoSize }
        return
    }
    foreach ($p in $procs) {
        Write-Host ("== {0} (PID {1}) 64bit={2} ==" -f $p.ProcessName, $p.Id, (-not [Environment]::Is64BitOperatingSystem -eq $false)) -ForegroundColor Cyan
        try {
            $mods = $p.Modules
        } catch {
            Write-Host ("无法读取模块列表: {0}" -f $_.Exception.Message) -ForegroundColor Red
            continue
        }
        Write-Host ("   模块总数: {0}" -f $mods.Count)
        Write-Host '   ---- 关注模块 ----'
        $mods | Where-Object { $_.ModuleName -match '^(d3d9|d3d11|dxgi|dinput8|xinput|vermintideconsole|steam_api|LightFX)' } |
            Sort-Object ModuleName |
            ForEach-Object {
                $mark = ''
                if ($_.FileName -and $_.FileName.ToLower().StartsWith($Game.ToLower())) { $mark = '  <== 来自游戏目录' }
                Write-Host ("   {0,-24} base=0x{1:X8} size={2,9} {3}{4}" -f $_.ModuleName, $_.BaseAddress, $_.ModuleMemorySize, $_.FileName, $mark)
            }
        Write-Host '   ---- 载入时间（按路径排序的前 15 个）----'
        $mods | Select-Object -First 15 | ForEach-Object { Write-Host ("   {0}  {1}" -f $_.ModuleName, $_.FileName) }
    }
}

function Remove-Probe {
    if (Test-Path $Probe) {
        Remove-Item $Probe -Force
        Write-Host ("已删除探针: {0}" -f $Probe) -ForegroundColor Green
    } else {
        Write-Host '探针不存在，无需清理。'
    }
}

if ($Check) { Show-Modules }
if ($Remove) { Remove-Probe }
if (-not $Check -and -not $Remove) {
    Write-Host '请指定 -Check 或 -Remove'
}
