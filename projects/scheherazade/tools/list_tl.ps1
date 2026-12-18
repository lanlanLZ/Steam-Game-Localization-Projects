$p = '__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese'
Write-Output ('rpy=' + (Get-ChildItem $p -Filter *.rpy).Count)
Write-Output ('rpyc=' + (Get-ChildItem $p -Filter *.rpyc).Count)
Get-ChildItem $p -Filter *.rpy | Sort-Object Length -Descending | Select-Object -First 6 Name, Length | Format-Table -AutoSize
