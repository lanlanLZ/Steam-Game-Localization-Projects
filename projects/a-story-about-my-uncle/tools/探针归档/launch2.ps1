$exe = "__STEAM_DIR__\steamapps\common\A Story About My Uncle\Binaries\Win32\ASAMU-Win32-Shipping.exe"
$dir = Split-Path $exe
$p = Start-Process -FilePath $exe -WorkingDirectory $dir -PassThru
foreach ($i in 1..10) {
  Start-Sleep -Seconds 2
  $q = Get-Process -Id $p.Id -ErrorAction SilentlyContinue
  if ($null -eq $q) { "t=" + ($i*2) + "s EXITED"; break }
  "t=" + ($i*2) + "s alive title='" + $q.MainWindowTitle + "' hwnd=" + $q.MainWindowHandle + " resp=" + $q.Responding
}
"DONE"
