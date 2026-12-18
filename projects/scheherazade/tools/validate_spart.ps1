$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& "$g\lib\windows-i686\python.exe" -O '__WORKSPACE__\validate_sparts.py' $args[0]
