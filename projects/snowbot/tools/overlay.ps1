param([string]$DictPath, [string]$Out)

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Runtime.WindowsRuntime
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W32 {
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

$enArr = New-Object System.Collections.ArrayList
$zhArr = New-Object System.Collections.ArrayList
foreach ($ln in (Get-Content -LiteralPath $DictPath -Encoding UTF8)) {
    if ($ln -notmatch "`t") { continue }
    $i = $ln.IndexOf("`t")
    [void]$enArr.Add($ln.Substring(0, $i))
    [void]$zhArr.Add($ln.Substring($i + 1))
}
"dict: $($enArr.Count)"

function Norm([string]$s) {
    $s = $s.ToLower()
    $s = [regex]::Replace($s, '[^a-z0-9 ]', ' ')
    return ([regex]::Replace($s, '\s+', ' ')).Trim()
}
function Lev([string]$a, [string]$b) {
    $n = $a.Length; $m = $b.Length
    if ($n -eq 0) { return $m }
    if ($m -eq 0) { return $n }
    $prev = New-Object 'int[]' ($m + 1)
    $cur = New-Object 'int[]' ($m + 1)
    for ($j = 0; $j -le $m; $j++) { $prev[$j] = $j }
    for ($i = 1; $i -le $n; $i++) {
        $cur[0] = $i
        for ($j = 1; $j -le $m; $j++) {
            $cost = 1
            if ($a[$i - 1] -eq $b[$j - 1]) { $cost = 0 }
            $v = $cur[$j - 1] + 1
            if (($prev[$j] + 1) -lt $v) { $v = $prev[$j] + 1 }
            if (($prev[$j - 1] + $cost) -lt $v) { $v = $prev[$j - 1] + $cost }
            $cur[$j] = $v
        }
        $tmp = $prev; $prev = $cur; $cur = $tmp
    }
    return $prev[$m]
}
function BestIndex([string]$text) {
    $t = Norm $text
    if ($t.Length -lt 2) { return -1 }
    $bi = -1; $bs = 0.0
    for ($k = 0; $k -lt $enArr.Count; $k++) {
        $e = Norm ([string]$enArr[$k])
        if ($e.Length -eq 0) { continue }
        if ($e -eq $t) { return $k }
        $sc = 0.0
        if ($e.Contains($t) -and $t.Length -ge 4) { $sc = 0.94 }
        elseif ($t.Contains($e) -and $e.Length -ge 6) { $sc = 0.90 }
        else {
            $d = Lev $t $e
            $max = $t.Length
            if ($e.Length -gt $max) { $max = $e.Length }
            $sc = 1.0 - ($d / $max)
        }
        if ($sc -gt $bs) { $bs = $sc; $bi = $k }
    }
    if ($bs -ge 0.62) { return $bi }
    return -1
}

$proc = Get-Process -Name 'SnowBot-Win64-Shipping' -ErrorAction SilentlyContinue
if (-not $proc) { 'game not running'; return }
$r = New-Object W32+RECT
[W32]::GetWindowRect($proc.MainWindowHandle, [ref]$r) | Out-Null
$w = $r.R - $r.L; $h = $r.B - $r.T
$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
$dc = $g.GetHdc()
[W32]::PrintWindow($proc.MainWindowHandle, $dc, 2) | Out-Null
$g.ReleaseHdc($dc); $g.Dispose()

$rect = New-Object System.Drawing.Rectangle 0, 0, $w, $h
$bd = $bmp.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$bytes = New-Object byte[] ($w * $h * 4)
[System.Runtime.InteropServices.Marshal]::Copy($bd.Scan0, $bytes, 0, $bytes.Length)
$bmp.UnlockBits($bd)
$buf = [System.Runtime.InteropServices.WindowsRuntime.WindowsRuntimeBufferExtensions]::AsBuffer($bytes)
$sb = $SoftwareBitmap::CreateCopyFromBuffer($buf, $PixelFormat::Bgra8, $w, $h)
$eng = $OcrEngine::TryCreateFromLanguage((New-Object $Language 'en-US'))
$res = Await ($eng.RecognizeAsync($sb)) ($OcrResult)
$lines = @($res.Lines)

$g2 = [System.Drawing.Graphics]::FromImage($bmp)
$g2.TextRenderingHint = 'AntiAliasGridFit'
$hit = 0
foreach ($line in $lines) {
    $wd = @($line.Words)
    if ($wd.Count -eq 0) { continue }
    $idx = BestIndex ([string]$line.Text)
    if ($idx -lt 0) { continue }
    $hit++
    $x = [double]$wd[0].BoundingRect.X
    $y = [double]$wd[0].BoundingRect.Y
    $bh = [double]$wd[0].BoundingRect.Height
    $zh = [string]$zhArr[$idx]
    $fs = [Math]::Max(12, $bh)
    $font = New-Object System.Drawing.Font 'Microsoft YaHei', $fs, ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
    $sz = $g2.MeasureString($zh, $font)
    $bg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(225, 6, 14, 26))
    $g2.FillRectangle($bg, [float]($x - 3), [float]($y - 3), [float]($sz.Width + 6), [float]($sz.Height + 6))
    $fg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(250, 235, 245, 255))
    $g2.DrawString($zh, $font, $fg, [float]($x - 3), [float]($y - 1))
    $bg.Dispose(); $fg.Dispose(); $font.Dispose()
}
$g2.Dispose()
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
"matched $hit / $($lines.Count)"
