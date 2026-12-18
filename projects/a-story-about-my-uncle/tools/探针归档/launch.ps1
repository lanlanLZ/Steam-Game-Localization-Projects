$exe = "__STEAM_DIR__\steamapps\common\A Story About My Uncle\Binaries\Win32\ASAMU-Win32-Shipping.exe"
$dir = Split-Path $exe
$p = Start-Process -FilePath $exe -WorkingDirectory $dir -PassThru
Start-Sleep -Seconds 3
"PID=" + $p.Id
Get-Process -Id $p.Id -ErrorAction SilentlyContinue | Select-Object Id, ProcessName, MainWindowTitle | Format-List
