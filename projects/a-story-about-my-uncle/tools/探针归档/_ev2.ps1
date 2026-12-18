$t = (Get-Date).AddMinutes(-8)
Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=$t} -ErrorAction SilentlyContinue |
  Where-Object { $_.Id -eq 1000 -or $_.Id -eq 1001 } |
  Select-Object -First 6 |
  ForEach-Object { "--- {0} Id={1}" -f $_.TimeCreated, $_.Id; ($_.Message -split "`n" | Select-String -Pattern 'Faulting module name|Exception code|Fault offset|Faulting application start' | ForEach-Object { $_.Line.Trim() }) }
