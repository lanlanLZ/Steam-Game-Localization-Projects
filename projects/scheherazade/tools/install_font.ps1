$ErrorActionPreference = 'Stop'
$root = '__STEAM_DIR__\steamapps\common\Scheherazade'
$game = Join-Path $root 'game'
$cn = '__WORKSPACE__\scheherazade_cn'
$py = Join-Path $root 'lib\windows-i686\python.exe'
$env:PYTHONPATH = (Join-Path $root 'lib\windows-i686\Lib') + ';' + (Join-Path $root 'lib\pythonlib2.7')

Copy-Item (Join-Path $cn 'patch\game\zz_cn.rpy') (Join-Path $game 'zz_cn.rpy') -Force
Copy-Item (Join-Path $cn 'patch\game\zz_cn_patterns.rpy') (Join-Path $game 'zz_cn_patterns.rpy') -Force
Copy-Item (Join-Path $cn 'data\tl\strings_add2.rpy') (Join-Path $game 'tl\chinese\strings_add2.rpy') -Force
Copy-Item (Join-Path $cn 'data\fonts\cn_w500.ttf') (Join-Path $game 'fonts\cn.ttf') -Force
Copy-Item (Join-Path $cn 'data\fonts\cn_w700.ttf') (Join-Path $game 'fonts\cn_bold.ttf') -Force

foreach ($f in @('zz_cn.rpyc','zz_cn_patterns.rpyc','zz_cn_audit.rpy','zz_cn_audit.rpyc','zz_cn_probe2.rpy','zz_cn_probe2.rpyc')) {
    Remove-Item (Join-Path $game $f) -Force -ErrorAction SilentlyContinue
}
Remove-Item (Join-Path $game 'tl\chinese\strings_add2.rpyc') -Force -ErrorAction SilentlyContinue

& $py -O (Join-Path $root 'Scheherazade.py') $root compile *> (Join-Path $cn 'data\logs\install_font.log')
"COMPILE_EXIT=$LASTEXITCODE"

Copy-Item (Join-Path $cn 'patch\game\zz_cn.rpy') (Join-Path $cn 'patch\game\zz_cn.rpy') -Force
Get-Item (Join-Path $game 'fonts\cn.ttf'), (Join-Path $game 'fonts\cn_bold.ttf') | ForEach-Object { $_.Name + '=' + $_.Length }
