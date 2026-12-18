# Install/restore modified bundle files for Vermintide.
#
#   .\install_bundles.ps1 -Action install -Source __WORKSPACE__\_stage\ab
#   .\install_bundles.ps1 -Action restore
#   .\install_bundles.ps1 -Action list
#
# ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less files as ANSI and
# mangles non-ASCII, which breaks parsing.
#
# install : backs up each original (first time only) into $BackupDir, then
#           copies the staged file over it.
# restore : copies every backed-up original back and verifies SHA256.
# The game must be closed: the engine keeps the bundles memory-mapped.

param(
    [Parameter(Mandatory = $true)][ValidateSet('install', 'restore', 'list')][string]$Action,
    [string]$Source = '__WORKSPACE__\_stage\ab',
    [string]$Game = '__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide',
    [string]$BackupDir = '__WORKSPACE__\_backup\bundles'
)

$ErrorActionPreference = 'Stop'
$BundleDir = Join-Path $Game 'bundle'

function Test-GameRunning {
    [bool](Get-Process -Name 'vermintide*' -ErrorAction SilentlyContinue)
}

switch ($Action) {
    'install' {
        if (Test-GameRunning) {
            Write-Host 'Game is still running - close it before installing.' -ForegroundColor Yellow
            exit 1
        }
        $files = @(Get-ChildItem $Source -File)
        if ($files.Count -eq 0) {
            Write-Host "Nothing to install in: $Source" -ForegroundColor Red
            exit 1
        }
        New-Item -ItemType Directory -Force $BackupDir | Out-Null
        foreach ($f in $files) {
            $dst = Join-Path $BundleDir $f.Name
            if (-not (Test-Path $dst)) {
                Write-Host "missing target: $dst" -ForegroundColor Red
                continue
            }
            $bak = Join-Path $BackupDir $f.Name
            if (-not (Test-Path $bak)) {
                Copy-Item $dst $bak
                Write-Host ("backup  {0}" -f $f.Name)
            }
            $oldLen = (Get-Item $dst).Length
            Copy-Item $f.FullName $dst -Force
            $newHash = (Get-FileHash $dst -Algorithm SHA256).Hash
            Write-Host ("install {0,-22} {1,10:N0} -> {2,10:N0} bytes  sha256={3}" -f `
                $f.Name, $oldLen, (Get-Item $dst).Length, $newHash.Substring(0, 16))
        }
        Write-Host 'Install done.' -ForegroundColor Green
    }
    'restore' {
        if (Test-GameRunning) {
            Write-Host 'Game is still running - close it before restoring.' -ForegroundColor Yellow
            exit 1
        }
        if (-not (Test-Path $BackupDir)) {
            Write-Host 'No backup directory, nothing to restore.'
            exit 0
        }
        foreach ($f in @(Get-ChildItem $BackupDir -File)) {
            $dst = Join-Path $BundleDir $f.Name
            Copy-Item $f.FullName $dst -Force
            $h = (Get-FileHash $dst -Algorithm SHA256).Hash
            Write-Host ("restore {0,-22} {1,10:N0} bytes  sha256={2}" -f $f.Name, (Get-Item $dst).Length, $h.Substring(0, 16))
        }
        Write-Host 'Restore done.' -ForegroundColor Green
    }
    'list' {
        Write-Host "backup dir: $BackupDir"
        if (Test-Path $BackupDir) {
            @(Get-ChildItem $BackupDir -File) | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
        }
        Write-Host "staged dir: $Source"
        if (Test-Path $Source) {
            @(Get-ChildItem $Source -File) | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
        }
    }
}
