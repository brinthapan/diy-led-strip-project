@echo off
REM Create Desktop Shortcut for Screen Color LED Sync

setlocal enabledelayedexpansion

REM Get the current directory
set "app_dir=%~dp0"
set "app_name=RGB LED Sync"

REM Get Desktop path
for /f "tokens=3" %%A in ('reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders" /v Desktop') do (
    set "desktop_path=%%A"
)

REM Create shortcut using VBScript
set "vbs_file=%temp%\create_shortcut.vbs"

(
    echo Set oWS = WScript.CreateObject("WScript.Shell"^)
    echo sLinkFile = "%desktop_path%\%app_name%.lnk"
    echo Set oLink = oWS.CreateShortcut(sLinkFile^)
    echo oLink.TargetPath = "%app_dir%start.bat"
    echo oLink.WorkingDirectory = "%app_dir%"
    echo oLink.Description = "Screen Color LED Sync System"
    echo oLink.Save
    echo WScript.Echo "Shortcut created successfully!"
) > "%vbs_file%"

cscript.exe "%vbs_file%"
del "%vbs_file%"

pause
