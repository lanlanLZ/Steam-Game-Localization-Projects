$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
Remove-Item "$g\traceback.txt" -ErrorAction SilentlyContinue
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
$env:DSH_CN_TEST = '1'
$env:DSH_CN_MENU = '1'
$env:DSH_CN_MENU_DELAY = '6'
$env:DSH_CN_MENU_OUT = '__WORKSPACE__/scheherazade_cn/shots/menu_check.png'
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" run *> '__WORKSPACE__\run_out.txt'
Write-Output "EXIT=$LASTEXITCODE"
Write-Output ("traceback=" + (Test-Path "$g\traceback.txt"))
if (Test-Path "$g\traceback.txt") { Get-Content "$g\traceback.txt" -Encoding UTF8 | Select-Object -First 20 }
Get-ChildItem '__WORKSPACE__\shots\menu_check.png' -ErrorAction SilentlyContinue | Select-Object Name,Length
