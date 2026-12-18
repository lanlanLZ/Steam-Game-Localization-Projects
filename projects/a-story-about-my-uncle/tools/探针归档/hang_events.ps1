$since = (Get-Date).AddMinutes(-45)
Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=$since} -ErrorAction SilentlyContinue |
  Where-Object { $_.Id -in 1000,1001,1002,9,1001 } |
  ForEach-Object {
    "===== $($_.TimeCreated) Id=$($_.Id) Provider=$($_.ProviderName)"
    ($_.Message -split "`r?`n" | Select-Object -First 18) -join "`n"
  }
