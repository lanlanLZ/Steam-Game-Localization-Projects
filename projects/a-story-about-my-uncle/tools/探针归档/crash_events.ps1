$ErrorActionPreference='SilentlyContinue'
Get-WinEvent -FilterHashtable @{LogName='Application'; ProviderName='Application Error'; StartTime=(Get-Date).AddHours(-3)} -MaxEvents 8 |
  ForEach-Object {
    "----- $($_.TimeCreated)"
    ($_.Message -split "`r?`n" | Select-Object -First 12) -join "`n"
  }
