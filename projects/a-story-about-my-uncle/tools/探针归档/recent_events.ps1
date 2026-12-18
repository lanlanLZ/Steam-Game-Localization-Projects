$ErrorActionPreference = 'Stop'
$since = (Get-Date).AddMinutes(-15)
$evts = Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=$since} -MaxEvents 15
foreach ($e in $evts) {
    Write-Output ('--- ' + $e.TimeCreated + ' | ' + $e.ProviderName + ' | Id=' + $e.Id)
    $lines = $e.Message -split "`r?`n"
    foreach ($l in $lines) {
        if ($l -match 'Faulting|Exception|错误|异常') { Write-Output ('    ' + $l.Trim()) }
    }
}
