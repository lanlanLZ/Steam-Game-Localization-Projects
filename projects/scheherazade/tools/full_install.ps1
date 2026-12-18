$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& "$g\lib\windows-i686\python.exe" -O '__WORKSPACE__\assemble_all.py'
& "$g\lib\windows-i686\python.exe" -O '__WORKSPACE__\install_all.py'
& "$g\lib\windows-i686\python.exe" -O "$g\Scheherazade.py" "$g" compile
Write-Output "COMPILE_EXIT=$LASTEXITCODE"
