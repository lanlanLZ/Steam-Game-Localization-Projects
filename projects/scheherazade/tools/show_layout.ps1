Get-ChildItem '__WORKSPACE__' -Filter '*tmp157_dump.txt' | Remove-Item -Force -ErrorAction SilentlyContinue
Write-Output '--- root files ---'
Get-ChildItem '__WORKSPACE__' -File | Select-Object Name, Length | Format-Table -AutoSize
Write-Output '--- root dirs ---'
Get-ChildItem '__WORKSPACE__' -Directory | Select-Object Name | Format-Table -AutoSize
Write-Output '--- scheherazade_cn ---'
Get-ChildItem '__WORKSPACE__\scheherazade_cn' | Select-Object Name, Length | Format-Table -AutoSize
Write-Output '--- sub dirs ---'
Get-ChildItem '__WORKSPACE__\scheherazade_cn' -Directory -Recurse | Select-Object FullName | Format-Table -AutoSize
