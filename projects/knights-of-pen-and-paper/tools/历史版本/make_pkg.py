import os, shutil, zipfile
root = r"__RELEASE_DIR__\KOPP1_汉化_Steam版"
if os.path.isdir(root): shutil.rmtree(root)
os.makedirs(os.path.join(root, "knightspp_Data"), exist_ok=True)
src = r"__WORKSPACE__\build\new\knightspp_Data"
for f in ("resources.assets", "resources.assets.resS"):
    shutil.copy(os.path.join(src, f), os.path.join(root, "knightspp_Data", f))

readme = """骑士经理 KOPP1 汉化补丁（Steam 5.6.5p3 版）
=========================================

本补丁只替换两个资源文件，不替换游戏程序：
  knightspp_Data\\resources.assets
  knightspp_Data\\resources.assets.resS

原理：保留 Steam 官方 5.6.5p3 本体的程序与 Steam 成就接口，
只把 3DM 老版汉化的中文文本与汉字字形图集移植进新版资源，
因此不会出现“战斗结算卡死、Steam 成就不解锁”的问题。

安装：
  1. 关闭游戏。
  2. 双击“安装-汉化.bat”，按提示确认游戏目录（脚本会自动从 Steam 库查找）。
  3. 脚本会把原版两个文件备份到游戏目录下的“_原版备份”文件夹，然后写入汉化文件。
  4. 启动游戏，语言保持 English 即可显示中文。

还原：
  双击“卸载-还原.bat”，把“_原版备份”里的原版文件复制回去。

说明 / 已知取舍：
  * 文本沿用 3DM 汉化原文（每个汉字之间保留原有的空格排版）。
  * 新版比老版多出的条目（例如万圣节活动 EN_Campaign_..._Halloween 等 186 条）暂无中文，保持英文。
  * 极少数字体为“描边字体”(munroStroke) 的小标签（例如 +2 Luck、2 pts 之类）暂未移植汉字，
    这些位置显示中文时可能缺字；其余界面全部中文。
  * 界面布局按英文宽度设计，个别长句可能换行或略超出边框，属正常现象。

文件校验（SHA256）：
"""
import hashlib
lines=[]
for f in ("knightspp_Data/resources.assets","knightspp_Data/resources.assets.resS"):
    h=hashlib.sha256(open(os.path.join(root,f),'rb').read()).hexdigest()
    lines.append(f"{f}  {h}")
readme = readme + "\n".join(lines) + "\n"
open(os.path.join(root,"说明.txt"),"w",encoding="utf-8-sig").write(readme)

bat_install = """@echo off
chcp 65001 >nul
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
echo.
pause
"""
open(os.path.join(root,"安装-汉化.bat"),"w",encoding="utf-8",newline="\r\n").write(bat_install)
bat_uninstall = """@echo off
chcp 65001 >nul
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0uninstall.ps1"
echo.
pause
"""
open(os.path.join(root,"卸载-还原.bat"),"w",encoding="utf-8",newline="\r\n").write(bat_uninstall)

ps_common = r'''
$ErrorActionPreference = "Stop"
function Find-KoppDir {
    $names = @("Knights of Pen and Paper")
    $libs = @()
    $reg = Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction SilentlyContinue
    if ($reg -and $reg.SteamPath) {
        $sp = $reg.SteamPath -replace "/", "\"
        $libs += $sp
        $vdf = Join-Path $sp "steamapps\libraryfolders.vdf"
        if (Test-Path $vdf) {
            foreach ($line in Get-Content $vdf) {
                if ($line -match '"path"\s+"([^"]+)"') { $libs += ($matches[1] -replace "\\\\", "\") }
            }
        }
    }
    foreach ($d in @("__STEAM_DIR__", "__STEAM_DIR__", "__STEAM_DIR__", "__STEAM_DIR__")) { $libs += $d }
    foreach ($lib in ($libs | Select-Object -Unique)) {
        foreach ($n in $names) {
            $c = Join-Path $lib ("steamapps\common\" + $n)
            if (Test-Path (Join-Path $c "knightspp.exe")) { return $c }
        }
    }
    return $null
}
'''
ps_install = ps_common + r'''
$dir = Find-KoppDir
if (-not $dir) {
    Write-Host "没有自动找到游戏目录。请把游戏目录（含 knightspp.exe 的文件夹）粘贴到这里：" -ForegroundColor Yellow
    $dir = Read-Host
    $dir = $dir.Trim('"')
}
if (-not (Test-Path (Join-Path $dir "knightspp.exe"))) {
    Write-Host "这个目录里没有 knightspp.exe，已取消。" -ForegroundColor Red
    exit 1
}
Write-Host ("游戏目录: " + $dir) -ForegroundColor Green
$data = Join-Path $dir "knightspp_Data"
$bak = Join-Path $data "_原版备份"
if (-not (Test-Path $bak)) { New-Item -ItemType Directory -Path $bak | Out-Null }
foreach ($f in @("resources.assets", "resources.assets.resS")) {
    $dst = Join-Path $data $f
    $b = Join-Path $bak $f
    if ((Test-Path $dst) -and -not (Test-Path $b)) { Copy-Item $dst $b -Force }
    Copy-Item (Join-Path $PSScriptRoot ("knightspp_Data\" + $f)) $dst -Force
    Write-Host ("已写入 " + $f) -ForegroundColor Green
}
Write-Host "安装完成。原版文件已备份到 knightspp_Data\_原版备份" -ForegroundColor Cyan
'''
ps_uninstall = ps_common + r'''
$dir = Find-KoppDir
if (-not $dir) {
    Write-Host "没有自动找到游戏目录。请把游戏目录粘贴到这里：" -ForegroundColor Yellow
    $dir = Read-Host
    $dir = $dir.Trim('"')
}
$data = Join-Path $dir "knightspp_Data"
$bak = Join-Path $data "_原版备份"
if (-not (Test-Path $bak)) { Write-Host "没有找到备份目录，无法还原。" -ForegroundColor Red; exit 1 }
foreach ($f in @("resources.assets", "resources.assets.resS")) {
    $b = Join-Path $bak $f
    if (Test-Path $b) { Copy-Item $b (Join-Path $data $f) -Force; Write-Host ("已还原 " + $f) -ForegroundColor Green }
}
Write-Host "还原完成。" -ForegroundColor Cyan
'''
open(os.path.join(root,"install.ps1"),"w",encoding="utf-8-sig",newline="\r\n").write(ps_install)
open(os.path.join(root,"uninstall.ps1"),"w",encoding="utf-8-sig",newline="\r\n").write(ps_uninstall)
print("package at", root)
for dirpath,_,files in os.walk(root):
    for f in files:
        p=os.path.join(dirpath,f); print(f, os.path.getsize(p))
