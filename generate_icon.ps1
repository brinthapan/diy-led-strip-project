# Generates a tiny (1x1 transparent) icon.ico in the current project folder
$pngBase64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII="
$png = [System.Convert]::FromBase64String($pngBase64)
$ms = New-Object System.IO.MemoryStream
# ICONDIR: reserved 0, type 1 (icon), count 1
$ms.WriteByte(0); $ms.WriteByte(0); $ms.WriteByte(1); $ms.WriteByte(0); $ms.WriteByte(1); $ms.WriteByte(0)
# ICONDIRENTRY: width, height, colorcount, reserved
$ms.WriteByte(1); $ms.WriteByte(1); $ms.WriteByte(0); $ms.WriteByte(0)
# wPlanes (2 bytes) and wBitCount (2 bytes) - set to 0 for PNG-based ICO entry
$ms.WriteByte(0); $ms.WriteByte(0); $ms.WriteByte(0); $ms.WriteByte(0)
# dwBytesInRes (4 bytes) - PNG data length (little endian)
$len = $png.Length
$ms.WriteByte([byte]($len -band 0xFF))
$ms.WriteByte([byte](($len -shr 8) -band 0xFF))
$ms.WriteByte([byte](($len -shr 16) -band 0xFF))
$ms.WriteByte([byte](($len -shr 24) -band 0xFF))
# dwImageOffset (4 bytes) - header size (6) + entry size (16) = 22
$offset = 22
$ms.WriteByte([byte]($offset -band 0xFF))
$ms.WriteByte([byte](($offset -shr 8) -band 0xFF))
$ms.WriteByte([byte](($offset -shr 16) -band 0xFF))
$ms.WriteByte([byte](($offset -shr 24) -band 0xFF))
# append PNG bytes
$ms.Write($png, 0, $png.Length)
$ms.Position = 0
$outPath = Join-Path $PSScriptRoot "icon.ico"
[System.IO.File]::WriteAllBytes($outPath, $ms.ToArray())
Write-Output "Wrote $outPath ($($ms.Length) bytes)"