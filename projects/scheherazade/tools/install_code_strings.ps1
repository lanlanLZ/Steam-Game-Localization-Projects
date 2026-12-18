$ErrorActionPreference = 'Stop'
$root = '__WORKSPACE__\scheherazade_cn'
$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$py = "$g\lib\windows-i686\python.exe"

Copy-Item "$root\patch\game\zz_cn_patterns.rpy" "$g\game\zz_cn_patterns.rpy" -Force
Copy-Item "$root\data\tl\strings_code.rpy" "$g\game\tl\chinese\strings_code.rpy" -Force
Copy-Item "$root\data\tl\strings_action.rpy" "$g\game\tl\chinese\strings_action.rpy" -Force
Copy-Item "$root\data\tl\strings_random.rpy" "$g\game\tl\chinese\strings_random.rpy" -Force
Remove-Item "$g\game\zz_cn_patterns.rpyc" -Force -ErrorAction SilentlyContinue
Remove-Item "$g\game\tl\chinese\strings_code.rpyc" -Force -ErrorAction SilentlyContinue
Remove-Item "$g\game\tl\chinese\strings_action.rpyc" -Force -ErrorAction SilentlyContinue

$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& $py -O "$g\Scheherazade.py" "$g" compile *> '__WORKSPACE__\scheherazade_cn\data\logs\install_code_strings.txt'
"COMPILE_EXIT=$LASTEXITCODE"
Get-ChildItem "$g\game\tl\chinese\strings_code.rpyc","$g\game\zz_cn_patterns.rpyc" -ErrorAction SilentlyContinue | Select-Object Name,Length
