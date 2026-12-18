Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]
function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}

$path = $args[0]
$StorageFile = [Type]::GetType('Windows.Storage.StorageFile, Windows.Foundation, ContentType=WindowsRuntime')
$FileAccessMode = [Type]::GetType('Windows.Storage.FileAccessMode, Windows.Foundation, ContentType=WindowsRuntime')
$BitmapDecoder = [Type]::GetType('Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime')
$SoftwareBitmap = [Type]::GetType('Windows.Graphics.Imaging.SoftwareBitmap, Windows.Foundation, ContentType=WindowsRuntime')
$OcrEngine = [Type]::GetType('Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime')
$OcrResult = [Type]::GetType('Windows.Media.Ocr.OcrResult, Windows.Foundation, ContentType=WindowsRuntime')
$Language = [Type]::GetType('Windows.Globalization.Language, Windows.Foundation, ContentType=WindowsRuntime')

$file = Await ($StorageFile::GetFileFromPathAsync($path)) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync($FileAccessMode::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$decoder = Await ($BitmapDecoder::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ($SoftwareBitmap)

$lang = New-Object $Language 'en-US'
$engine = $OcrEngine::TryCreateFromLanguage($lang)
if (-not $engine) { 'no engine'; return }
$result = Await ($engine.RecognizeAsync($bitmap)) ($OcrResult)

foreach ($line in $result.Lines) {
    $w = $line.Words
    $x = [int]$w[0].BoundingRect.X
    $y = [int]$w[0].BoundingRect.Y
    $h = [int]$w[0].BoundingRect.Height
    "{0},{1},{2}`t{3}" -f $x, $y, $h, $line.Text
}
