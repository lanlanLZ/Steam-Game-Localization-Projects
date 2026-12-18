$g = '__STEAM_DIR__\steamapps\common\Scheherazade'
Get-ChildItem "$g\traceback.txt", "$g\log.txt", "$g\errors.txt" -ErrorAction SilentlyContinue | Select-Object Name, Length, LastWriteTime | Format-List
if (Test-Path "$g\traceback.txt") {
    Write-Output '==== traceback ===='
    Get-Content "$g\traceback.txt" -Encoding UTF8 | Select-Object -First 40
}
Write-Output '==== log tail ===='
Get-Content "$g\log.txt" -Encoding UTF8 -Tail 40
