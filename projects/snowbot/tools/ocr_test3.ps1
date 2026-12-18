param([string]$Path)

Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Runtime.WindowsRuntime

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

$bmp = [System.Drawing.Bitmap]::FromFile($Path)
$w = $bmp.Width; $h = $bmp.Height
$rect = New-Object System.Drawing.Rectangle 0, 0, $w, $h
$data = $bmp.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$bytes = New-Object byte[] ($w * $h * 4)
[System.Runtime.InteropServices.Marshal]::Copy($data.Scan0, $bytes, 0, $bytes.Length)
$bmp.UnlockBits($data)
$bmp.Dispose()

$buffer = [System.Runtime.InteropServices.WindowsRuntime.WindowsRuntimeBufferExtensions]::AsBuffer($bytes)
$sb = $SoftwareBitmap::CreateCopyFromBuffer($buffer, $PixelFormat::Bgra8, $w, $h)

$lang = New-Object $Language 'en-US'
$engine = $OcrEngine::TryCreateFromLanguage($lang)
if (-not $engine) { 'no engine'; return }
$result = Await ($engine.RecognizeAsync($sb)) ($OcrResult)

foreach ($line in $result.Lines) {
    $wd = $line.Words
    $x = [int]$wd[0].BoundingRect.X
    $y = [int]$wd[0].BoundingRect.Y
    $hh = [int]$wd[0].BoundingRect.Height
    "{0},{1},{2}`t{3}" -f $x, $y, $hh, $line.Text
}
