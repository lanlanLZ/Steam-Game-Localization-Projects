$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& "$g\lib\windows-i686\python.exe" -O '__WORKSPACE__\make_keys.py'
Remove-Item "$g\traceback.txt" -Force -ErrorAction SilentlyContinue
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" dshchk | Out-Null
Write-Output ("traceback=" + (Test-Path "$g\traceback.txt"))
Get-Content '__WORKSPACE__\cn_dump\check.txt' -Encoding UTF8 | Select-Object -First 8
