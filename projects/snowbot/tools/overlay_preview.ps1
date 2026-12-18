param([string]$DictPath, [string]$Out)

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Runtime.WindowsRuntime
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win3 {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  public struct RECT { public int L, T, R, B; }
}
"@

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]
function Await($op, $type) {
    $t = $asTaskGeneric.MakeGenericMethod($type).Invoke($null, @($op))
    $t.Wait(-1) | Out-Null
    $t.Result
}

$SoftwareBitmap = [Type]::GetType('Windows.Graphics.Imaging.SoftwareBitmap, Windows.Foundation, ContentType=WindowsRuntime')
$OcrEngine = [Type]::GetType('Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime')
$OcrResult = [Type]::GetType('Windows.Media.Ocr.OcrResult, Windows.Foundation, ContentType=WindowsRuntime')
$Language = [Type]::GetType('Windows.Globalization.Language, Windows.Foundation, ContentType=WindowsRuntime')
$PixelFormat = [Type]::GetType('Windows.Graphics.Imaging.BitmapPixelFormat, Windows.Foundation, ContentType=WindowsRuntime')

$lines2 = @(Get-Content -LiteralPath $DictPath -Encoding UTF8 | Where-Object { $_ -match "`t" })
$enArr = @(); $zhArr = @()
foreach ($ln in $lines2) { $parts = $ln -split "`t", 2; $enArr += $parts[0]; $zhArr += $parts[1] }
"dict: $($entries)"

function Normalize([string]$s) {
    $s = $s.ToLowerInvariant()
    $s = [regex]::Replace($s, '[^a-z0-9 ]', ' ')
    $s = [regex]::Replace($s, '\s+', ' ').Trim()
    return $s
}
function Lev([string]$a, [string]$b) {
    $n = $a.Length; $m = $b.Length
    if ($n -eq 0) { return $m }
    if ($m -eq 0) { return $n }
    $prev = New-Object int[] ($m + 1); $cur = New-Object int[] ($m + 1)
    for ($j = 0; $j -le $m; $j++) { $prev[$j] = $j }
    for ($i = 1; $i -le $n; $i++) {
        $cur[0] = $i
        for ($j = 1; $j -le $m; $j++) {
            $cost = 0; if ($a[$i-1] -ne $b[$j-1]) { $cost = 1 }
            $cur[$j] = [Math]::Min([Math]::Min($cur[$j-1]+1, $prev[$j]+1), $prev[$j-1]+$cost)
        }
        $t = $prev; $prev = $cur; $cur = $t
    }
    return $prev[$m]
}

function Get-BestIndex([string]$text) {
    $t = Normalize $text
    if ($t.Length -lt 2) { return -1 }
    $bestIdx = -1; $bestScore = 0.0
    for ($k = 0; $k -lt $entries; $k++) {
        $e = Normalize ([string]$enArr[$k])
        if ($e.Length -eq 0) { continue }
        if ($e -eq $t) { return $k }
        $score = 0.0
        if ($e.Contains($t) -and $t.Length -ge 4) { $score = 0.94 }
        elseif ($t.Contains($e) -and $e.Length -ge 6) { $score = 0.9 }
        else {
            $dd = Lev $t $e
            $score = 1.0 - ($dd / [Math]::Max($t.Length, $e.Length))
        }
        if ($score -gt $bestScore) { $bestScore = $score; $bestIdx = $k }
    }
    if ($bestScore -ge 0.62) { return $bestIdx }
    return -1
}

$proc = Get-Process -Name 'SnowBot-Win64-Shipping' -ErrorAction SilentlyContinue
if (-not $proc) { 'game not running'; return }
$h = $proc.MainWindowHandle
$r = New-Object Win3+RECT
[Win3]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.R - $r.L; $ht = $r.B - $r.T

$bmp = New-Object System.Drawing.Bitmap $w, $ht
$gg = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $gg.GetHdc(); [Win3]::PrintWindow($h, $hdc, 2) | Out-Null; $gg.ReleaseHdc($hdc); $gg.Dispose()

$rect = New-Object System.Drawing.Rectangle 0, 0, $w, $ht
$data = $bmp.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$bytes = New-Object byte[] ($w * $ht * 4)
[System.Runtime.InteropServices.Marshal]::Copy($data.Scan0, $bytes, 0, $bytes.Length)
$bmp.UnlockBits($data)
$buffer = [System.Runtime.InteropServices.WindowsRuntime.WindowsRuntimeBufferExtensions]::AsBuffer($bytes)
$sb = $SoftwareBitmap::CreateCopyFromBuffer($buffer, $PixelFormat::Bgra8, $w, $ht)
$engine = $OcrEngine::TryCreateFromLanguage((New-Object $Language 'en-US'))
$result = Await ($engine.RecognizeAsync($sb)) ($OcrResult)
$lines = @($result.Lines)

$g2 = [System.Drawing.Graphics]::FromImage($bmp)
$g2.SmoothingMode = 'AntiAlias'
$g2.TextRenderingHint = 'AntiAliasGridFit'
$hit = 0
foreach ($line in $lines) {
    $wd = @($line.Words)
    if ($wd.Count -eq 0) { continue }
    $idx = Get-BestIndex ([string]$line.Text)
    if ($idx -lt 0) { continue }
    $hit++
    $x = [double]$wd[0].BoundingRect.X
    $y = [double]$wd[0].BoundingRect.Y
    $bh = [double]$wd[0].BoundingRect.Height
    $zh = [string]$zhArr[$idx]
    $zh = $zh -replace "`r?`n", ' '
    $fontSize = [Math]::Max(12, $bh * 1.0)
    $font = New-Object System.Drawing.Font 'Microsoft YaHei', $fontSize, ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
    $sz = $g2.MeasureString($zh, $font)
    $pad = 3
    $brushBg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(225, 6, 14, 26))
    $g2.FillRectangle($brushBg, [float]($x - $pad), [float]($y - $pad), [float]($sz.Width + 2*$pad), [float]($sz.Height + 2*$pad))
    $brushFg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(250, 235, 245, 255))
    $g2.DrawString($zh, $font, $brushFg, [float]($x - $pad), [float]($y - $pad + 2))
    $brushBg.Dispose(); $brushFg.Dispose(); $font.Dispose()
}
$g2.Dispose()
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
"matched $hit / $($lines.Count)"


