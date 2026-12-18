$ErrorActionPreference = 'Stop'
$root = '__WORKSPACE__\scheherazade_cn'
$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$py = "$g\lib\windows-i686\python.exe"

Copy-Item "$root\patch\game\zz_cn_patterns.rpy" "$g\game\zz_cn_patterns.rpy" -Force
Copy-Item "$root\tools\zz_cn_verify.rpy" "$g\game\zz_cn_verify.rpy" -Force
Copy-Item "$root\data\tl\strings_locations.rpy" "$g\game\tl\chinese\strings_locations.rpy" -Force
Copy-Item "$root\data\tl\strings_action_extra.rpy" "$g\game\tl\chinese\strings_action_extra.rpy" -Force
Remove-Item "$g\game\zz_cn_patterns.rpyc","$g\game\zz_cn_verify.rpyc","$g\game\tl\chinese\strings_locations.rpyc","$g\game\tl\chinese\strings_action_extra.rpyc" -Force -ErrorAction SilentlyContinue

$env:PYTHONPATH = "$g\lib\windows-i686\Lib;$g\lib\pythonlib2.7"
$env:PYTHONIOENCODING = 'utf-8'
& $py -O "$g\Scheherazade.py" "$g" compile 2>&1 | Select-Object -Last 3
"COMPILE_EXIT=$LASTEXITCODE"

& $py -O "$g\Scheherazade.py" "$g" dshverify 2>&1 | Select-Object -Last 3
"VERIFY_EXIT=$LASTEXITCODE"
Get-Content "$root\data\cn_dump\verify.txt" -Encoding UTF8 | Select-Object -Last 22
