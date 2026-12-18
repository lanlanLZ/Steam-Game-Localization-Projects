$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& "$g\lib\windows-i686\python.exe" -O '__WORKSPACE__\calc_missing.py'
Write-Output '---- sample ----'
if (Test-Path '__WORKSPACE__\cn_dump\missing.txt') {
    Get-Content '__WORKSPACE__\cn_dump\missing.txt' -Encoding UTF8 | Select-Object -First 40
}
