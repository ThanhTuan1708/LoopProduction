# Dò khuôn mặt bằng Windows.Media.FaceAnalysis (có sẵn trong Windows). Vào: danh sách đường dẫn ảnh (tệp), ra: JSON lines.
param([string]$DsTep, [string]$Ra)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime]
$null = [Windows.Media.FaceAnalysis.FaceDetector, Windows.Media.FaceAnalysis, ContentType = WindowsRuntime]
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t) { $m = $asTaskGeneric.MakeGenericMethod($t); $task = $m.Invoke($null, @($op)); $null = $task.Wait(-1); $task.Result }

$det = Await ([Windows.Media.FaceAnalysis.FaceDetector]::CreateAsync()) ([Windows.Media.FaceAnalysis.FaceDetector])
$det.MinDetectableFaceSize = New-Object Windows.Graphics.Imaging.BitmapSize -Property @{ Width = 18; Height = 18 }
$out = New-Object System.Collections.Generic.List[string]
foreach ($p in Get-Content -Encoding UTF8 $DsTep) {
  try {
    $f = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p)) ([Windows.Storage.StorageFile])
    $s = Await ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $w = $dec.PixelWidth; $h = $dec.PixelHeight; $k = [Math]::Min(1.0, 1400.0 / [Math]::Max($w, $h))
    $tf = New-Object Windows.Graphics.Imaging.BitmapTransform
    $tf.ScaledWidth = [uint32][Math]::Round($w * $k); $tf.ScaledHeight = [uint32][Math]::Round($h * $k)
    $bmp = Await ($dec.GetSoftwareBitmapAsync([Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8, [Windows.Graphics.Imaging.BitmapAlphaMode]::Premultiplied, $tf,
                  [Windows.Graphics.Imaging.ExifOrientationMode]::RespectExifOrientation, [Windows.Graphics.Imaging.ColorManagementMode]::DoNotColorManage)) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $g = [Windows.Graphics.Imaging.SoftwareBitmap]::Convert($bmp, [Windows.Graphics.Imaging.BitmapPixelFormat]::Gray8); $faces = Await ($det.DetectFacesAsync($g)) ([System.Collections.Generic.IList[Windows.Media.FaceAnalysis.DetectedFace]])
    $box = @($faces | ForEach-Object { '[' + $_.FaceBox.X + ',' + $_.FaceBox.Y + ',' + $_.FaceBox.Width + ',' + $_.FaceBox.Height + ']' }) -join ','
    $out.Add('{"p":' + (ConvertTo-Json ([string]$p) -Compress) + ',"w":' + $bmp.PixelWidth + ',"h":' + $bmp.PixelHeight + ',"mat":[' + $box + ']}')
    $s.Dispose(); $bmp.Dispose()
  } catch { $out.Add('{"p":' + (ConvertTo-Json ([string]$p) -Compress) + ',"loi":' + (ConvertTo-Json "$_" -Compress) + '}') }
}
[System.IO.File]::WriteAllLines($Ra, $out, (New-Object System.Text.UTF8Encoding $false))
