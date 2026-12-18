$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
Get-ChildItem '__WORKSPACE__\shots\auto_*.png' | Select-Object Name, LastWriteTime | Format-Table -AutoSize
Write-Output ('log=' + (Get-Item "$g\log.txt").LastWriteTime)
Write-Output '---- run_out tail ----'
Get-Content '__WORKSPACE__\run_out.txt' -Encoding UTF8 -Tail 15
