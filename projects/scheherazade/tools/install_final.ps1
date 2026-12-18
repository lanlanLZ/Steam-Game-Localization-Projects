$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& "$g\lib\windows-i686\python.exe" -O '__WORKSPACE__\build_final_strings.py'
Copy-Item '__WORKSPACE__\zz_cn_patterns.rpy' "$g\game\zz_cn_patterns.rpy" -Force
Copy-Item '__WORKSPACE__\cn_all\tl\strings_final.rpy' "$g\game\tl\chinese\strings_final.rpy" -Force
Remove-Item "$g\game\zz_cn_patterns.rpyc", "$g\game\tl\chinese\strings_final.rpyc" -Force -ErrorAction SilentlyContinue
Remove-Item "$g\traceback.txt" -Force -ErrorAction SilentlyContinue
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" compile
Write-Output "COMPILE_EXIT=$LASTEXITCODE"
Write-Output ("traceback=" + (Test-Path "$g\traceback.txt"))
