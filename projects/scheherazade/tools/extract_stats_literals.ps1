$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$env:PYTHONPATH = "$g\lib\pythonlib2.7;$g\lib\windows-i686\Lib"
$env:PYTHONIOENCODING = 'utf-8'
& "$g\lib\windows-i686\python.exe" -O '__WORKSPACE__\scheherazade_cn\tools\extract_stats_literals.py'
