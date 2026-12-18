$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
Copy-Item '__WORKSPACE__\cn_all\tl\strings_more.rpy' "$g\game\tl\chinese\strings_more.rpy" -Force
Remove-Item "$g\game\tl\chinese\strings_more.rpyc" -Force -ErrorAction SilentlyContinue
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
Remove-Item "$g\traceback.txt" -Force -ErrorAction SilentlyContinue
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" compile
Write-Output "COMPILE_EXIT=$LASTEXITCODE"
Write-Output ("traceback=" + (Test-Path "$g\traceback.txt"))
