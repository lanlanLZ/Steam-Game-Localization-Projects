$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
$p = '__WORKSPACE__\scheherazade_cn\patch\game'
New-Item -ItemType Directory -Force -Path "$p\fonts" | Out-Null
New-Item -ItemType Directory -Force -Path "$p\tl\chinese" | Out-Null
Copy-Item "$g\game\fonts\cn.ttf" "$p\fonts\cn.ttf" -Force
Copy-Item "$g\game\tl\chinese\*.rpy" "$p\tl\chinese\" -Force
Copy-Item "$g\game\zz_cn.rpy" "$p\zz_cn.rpy" -Force
Write-Output ("font=" + (Test-Path "$p\fonts\cn.ttf"))
Write-Output ("tl_count=" + (Get-ChildItem "$p\tl\chinese" -Filter *.rpy).Count)
Write-Output ("patch_files=" + ((Get-ChildItem $p -File | Measure-Object).Count))
