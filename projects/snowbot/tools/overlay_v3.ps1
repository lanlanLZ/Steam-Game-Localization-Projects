param([string]$DictPath)

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Runtime.WindowsRuntime
Add-Type -ReferencedAssemblies System.Windows.Forms, System.Drawing -TypeDefinition @"
using System;
using System.Drawing;
using System.Windows.Forms;
public class OverlayForm2 : Form {
    public OverlayForm2() {
        this.DoubleBuffered = true;
        this.SetStyle(ControlStyles.OptimizedDoubleBuffer | ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint, true);
        this.UpdateStyles();
    }
}
"@
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W32d {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr h, int i);
  [DllImport("user32.dll")] public static extern int SetWindowLong(IntPtr h, int i, int v);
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
Write-Host "dict entries: $($enArr.Count)"

function Norm([string]$s) {
    $s = $s.ToLower()
    $s = [regex]::Replace($s, '[^a-z0-9 ]', ' ')
    return ([regex]::Replace($s, '\s+', ' ')).Trim()
}
function Lev([string]$a, [string]$b) {
    $n = $a.Length; $m = $b.Length
    if ($n -eq 0) { return $m }
    if ($m -eq 0) { return $n }
    $prev = New-Object 'int[]' ($m + 1); $cur = New-Object 'int[]' ($m + 1)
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

$script:lastKey = ''
$script:canvas = $null
$script:form = New-Object OverlayForm2
$script:form.FormBorderStyle = 'None'
$script:form.StartPosition = 'Manual'
$script:form.TopMost = $true
$script:form.ShowInTaskbar = $false
$script:form.BackColor = [System.Drawing.Color]::FromArgb(1, 2, 3)
$script:form.TransparencyKey = [System.Drawing.Color]::FromArgb(1, 2, 3)
$script:form.Width = 300; $script:form.Height = 300
$script:form.Add_Paint({
    param($s, $e)
    if ($script:canvas) { $e.Graphics.DrawImageUnscaled($script:canvas, 0, 0) }
})
$script:form.Show()
$ex = [W32d]::GetWindowLong($script:form.Handle, -20)
[W32d]::SetWindowLong($script:form.Handle, -20, ($ex -bor 0x20 -bor 0x80000)) | Out-Null

function Get-FontSize([double]$lineH) {
    $fs = [Math]::Round($lineH)
    if ($fs -lt 13) { $fs = 13 }
    if ($fs -gt 30) { $fs = 30 }
    return $fs
}

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 500
$script:tick = {
    $proc = Get-Process -Name 'SnowBot-Win64-Shipping' -ErrorAction SilentlyContinue
    if (-not $proc) { return }
    $r = New-Object W32d+RECT
    [W32d]::GetWindowRect($proc.MainWindowHandle, [ref]$r) | Out-Null
    $w = $r.R - $r.L; $h = $r.B - $r.T
    if ($w -lt 200 -or $h -lt 200) { return }
    if ($script:form.Left -ne $r.L -or $script:form.Top -ne $r.T -or $script:form.Width -ne $w -or $script:form.Height -ne $h) {
        $script:form.Bounds = New-Object System.Drawing.Rectangle $r.L, $r.T, $w, $h
    }

    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $dc = $g.GetHdc()
    [W32d]::PrintWindow($proc.MainWindowHandle, $dc, 2) | Out-Null
    $g.ReleaseHdc($dc); $g.Dispose()
    $rect = New-Object System.Drawing.Rectangle 0, 0, $w, $h
    $bd = $bmp.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $bytes = New-Object byte[] ($w * $h * 4)
    [System.Runtime.InteropServices.Marshal]::Copy($bd.Scan0, $bytes, 0, $bytes.Length)
    $bmp.UnlockBits($bd)

    $buf = [System.Runtime.InteropServices.WindowsRuntime.WindowsRuntimeBufferExtensions]::AsBuffer($bytes)
    $sb = $SoftwareBitmap::CreateCopyFromBuffer($buf, $PixelFormat::Bgra8, $w, $h)
    $eng = $OcrEngine::TryCreateFromLanguage((New-Object $Language 'en-US'))
    if (-not $eng) { $bmp.Dispose(); return }
    $res = Await ($eng.RecognizeAsync($sb)) ($OcrResult)

    $items = New-Object System.Collections.ArrayList
    foreach ($line in @($res.Lines)) {
        $wd = @($line.Words)
        if ($wd.Count -eq 0) { continue }
        $idx = BestIndex ([string]$line.Text)
        if ($idx -lt 0) { continue }
        $enLen = ([string]$enArr[$idx]).Length
        $lnLen = ([string]$line.Text).Length
        if ($enLen -gt [Math]::Max(20, $lnLen * 1.6)) { continue }
        $x = [double]$wd[0].BoundingRect.X
        $y = [double]$wd[0].BoundingRect.Y
        $bh = [double]$wd[0].BoundingRect.Height
        $last = $wd[$wd.Count - 1]
        $lineW = ($last.BoundingRect.X + $last.BoundingRect.Width) - $x
        [void]$items.Add([pscustomobject]@{ Idx = $idx; X = $x; Y = $y; H = [Math]::Round($bh); W = $lineW })
    }

    $key = ($items | ForEach-Object { "{0}:{1:N0}:{2:N0}:{3:N0}" -f $_.Idx, $_.X, $_.Y, $_.H }) -join '|'
    if ($key -eq $script:lastKey) { $bmp.Dispose(); return }
    $script:lastKey = $key

    $canvas = New-Object System.Drawing.Bitmap $w, $h
    $g2 = [System.Drawing.Graphics]::FromImage($canvas)
    $g2.Clear([System.Drawing.Color]::FromArgb(1, 2, 3))
    $g2.TextRenderingHint = 'AntiAliasGridFit'
    $g2.SmoothingMode = 'AntiAlias'
    foreach ($it in $items) {
        $zh = [string]$zhArr[$it.Idx]
        $fs = Get-FontSize $it.H
        $font = New-Object System.Drawing.Font 'Microsoft YaHei', $fs, ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Pixel)
        $sz = $g2.MeasureString($zh, $font)
        $boxW = [Math]::Max($sz.Width, $it.W) + 10
        $boxH = [Math]::Max($sz.Height, $it.H) + 6
        $bx = $it.X - 5
        $by = $it.Y - 3

        # 取画面底色，做成半透明底，避免"黑框"
        $sr = 0; $sg = 0; $sbb = 0; $sn = 0
        $sy = [int]($it.Y - 9)
        if ($sy -lt 0) { $sy = 0 }
        $x1 = [int]$it.X
        $x2 = [int]($it.X + [Math]::Min($it.W, 60))
        for ($sx = $x1; $sx -lt $x2; $sx += 5) {
            if ($sx -ge 0 -and $sx -lt $w -and $sy -lt $h) {
                $px = $bmp.GetPixel($sx, $sy)
                $sr += $px.R; $sg += $px.G; $sbb += $px.B; $sn++
            }
        }
        if ($sn -gt 0) { $sr = [int]($sr / $sn); $sg = [int]($sg / $sn); $sbb = [int]($sbb / $sn) }
        else { $sr = 12; $sg = 22; $sbb = 34 }

        $bg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(238, $sr, $sg, $sbb))
        $g2.FillRectangle($bg, [float]$bx, [float]$by, [float]$boxW, [float]$boxH)
        $fg = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 240, 248, 255))
        $g2.DrawString($zh, $font, $fg, [float]($bx + 4), [float]($by + ($boxH - $sz.Height) / 2))
        $bg.Dispose(); $fg.Dispose(); $font.Dispose()
    }
    $g2.Dispose()
    $bmp.Dispose()
    if ($script:canvas) { $script:canvas.Dispose() }
    $script:canvas = $canvas
    $script:form.Invalidate()
}
$timer.Add_Tick($script:tick)
$timer.Start()
[System.Windows.Forms.Application]::Run($script:form)

