$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
Remove-Item '__WORKSPACE__\shots\auto_*.png' -Force -ErrorAction SilentlyContinue
Remove-Item '__WORKSPACE__\cn_dump\text_seen.txt' -Force -ErrorAction SilentlyContinue
Remove-Item "$g\traceback.txt" -Force -ErrorAction SilentlyContinue
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
$env:DSH_CN_TEST = '1'
$env:DSH_CN_AUTO = '1'
$env:DSH_CN_AUTO_MENU = '1'
$env:DSH_CN_AUTO_SHOTS = '14'
$env:DSH_CN_AUTO_DISMISS = '0.04'
$env:DSH_CN_AUTO_PERIOD = '15.0'
$env:DSH_CN_LOG = '1'
$env:DSH_CN_LABEL = ''
$env:RENPY_SKIP_SPLASHSCREEN = '1'
$env:RENPY_SKIP_MAIN_MENU = '1'
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" run *> '__WORKSPACE__\run_out.txt'
Write-Output "EXIT=$LASTEXITCODE"
Write-Output ("traceback=" + (Test-Path "$g\traceback.txt"))
