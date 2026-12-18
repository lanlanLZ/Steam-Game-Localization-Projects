$exe = '__STEAM_DIR__\steamapps\common\SnowBot\SnowBot.exe'
$out = '__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\shots'
New-Item -ItemType Directory -Force -Path $out | Out-Null

$p = Start-Process -FilePath $exe -ArgumentList '-windowed','-ResX=1280','-ResY=720' -PassThru
"started pid=$($p.Id)"

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms

function Save-Shot($path) {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
}

Start-Sleep -Seconds 25
Save-Shot (Join-Path $out 'shot_25s.png')
Start-Sleep -Seconds 15
Save-Shot (Join-Path $out 'shot_40s.png')
Get-Process -Name 'SnowBot*' -ErrorAction SilentlyContinue | Select-Object Id, ProcessName, MainWindowTitle
