$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
Copy-Item '__WORKSPACE__\zz_cn_patterns.rpy' "$g\game\zz_cn_patterns.rpy" -Force
Remove-Item "$g\game\zz_cn_patterns.rpyc" -Force -ErrorAction SilentlyContinue
Remove-Item '__WORKSPACE__\shots\journal_cn4.png' -Force -ErrorAction SilentlyContinue
Remove-Item "$g\traceback.txt" -Force -ErrorAction SilentlyContinue
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" compile
Write-Output "COMPILE_EXIT=$LASTEXITCODE"
$env:DSH_CN_TEST = '1'
$env:DSH_CN_AUTO = '1'
$env:DSH_CN_AUTO_MENU = '1'
$env:DSH_CN_AUTO_SHOTS = '40'
$env:DSH_CN_AUTO_DISMISS = '0.03'
$env:DSH_CN_AUTO_PERIOD = '30.0'
$env:DSH_CN_STOP_SCREEN = 'journal'
$env:DSH_CN_STOP_SHOT = '__WORKSPACE__/scheherazade_cn/shots/journal_cn4.png'
$env:DSH_CN_LABEL = ''
$env:RENPY_SKIP_SPLASHSCREEN = '1'
$env:RENPY_SKIP_MAIN_MENU = '1'
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" run *> '__WORKSPACE__\run_out.txt'
Write-Output "EXIT=$LASTEXITCODE"
Write-Output ("shot=" + (Test-Path '__WORKSPACE__\shots\journal_cn4.png'))
Write-Output ("traceback=" + (Test-Path "$g\traceback.txt"))
