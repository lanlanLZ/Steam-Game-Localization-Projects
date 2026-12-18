$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
Copy-Item '__WORKSPACE__\zz_cn_patterns.rpy' "$g\game\zz_cn_patterns.rpy" -Force
Remove-Item "$g\game\zz_cn_patterns.rpyc" -Force -ErrorAction SilentlyContinue
Remove-Item "$g\traceback.txt" -Force -ErrorAction SilentlyContinue
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" compile
Write-Output "COMPILE_EXIT=$LASTEXITCODE"
