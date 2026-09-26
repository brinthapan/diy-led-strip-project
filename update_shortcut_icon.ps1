# Updates the desktop shortcut for the app to use icon_fixed.ico if present
$appName = "RGB LED Sync"
$desktop = [Environment]::GetFolderPath('Desktop')
$linkPath = Join-Path $desktop "$appName.lnk"
$iconPath = Join-Path $PSScriptRoot 'icon_fixed.ico'

if (-not (Test-Path $linkPath)) {
    Write-Output "Shortcut not found: $linkPath"
    exit 1
}
if (-not (Test-Path $iconPath)) {
    Write-Output "Icon not found: $iconPath"
    exit 1
}

$ws = New-Object -ComObject WScript.Shell
$shortcut = $ws.CreateShortcut($linkPath)
$shortcut.IconLocation = $iconPath
$shortcut.Save()
Write-Output "Updated shortcut to use $iconPath"