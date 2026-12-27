@echo off
setlocal
set "PLAYER=%~dp0..\auto-ui\crates\autographics-auto-driver\target\release\age-2d-window.exe"
if defined AGE_2D_WINDOW set "PLAYER=%AGE_2D_WINDOW%"
if not exist "%PLAYER%" (
    echo AGE 2D player missing. Build age-2d-window or set AGE_2D_WINDOW. See README.md.
    exit /b 1
)
"%PLAYER%" --project "%~dp0game" --window
exit /b %errorlevel%
