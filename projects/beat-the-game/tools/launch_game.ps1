$game = '__STEAM_DIR__\steamapps\common\Beat The Game'
$log  = '__PROJECT_ROOT__\00_勘察\game.log'
if (Test-Path $log) { Remove-Item $log -Force }
Start-Process -FilePath (Join-Path $game 'beat.exe') -WorkingDirectory $game -ArgumentList @('-logFile', $log)
Start-Sleep -Seconds 8
(Get-Process beat -ErrorAction SilentlyContinue).Count
Test-Path $log
