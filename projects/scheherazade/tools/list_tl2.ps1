$p = '__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese'
$names = Get-ChildItem $p -Filter *.rpy | Select-Object -ExpandProperty Name
$dups = $names | Group-Object | Where-Object { $_.Count -gt 1 }
Write-Output ('unique=' + ($names | Sort-Object -Unique).Count)
$dups | Format-Table Name, Count -AutoSize
$names | Sort-Object | Select-Object -First 10
