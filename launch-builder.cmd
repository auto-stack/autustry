@echo off
setlocal
set "PLAYER=%~dp0..\auto-ui\crates\autographics-auto-driver\target\debug\age-2d-window.exe"
if exist "%~dp0out\age-2d-window.exe" set "PLAYER=%~dp0out\age-2d-window.exe"
if defined AGE_2D_WINDOW set "PLAYER=%AGE_2D_WINDOW%"
if not exist "%PLAYER%" (
    echo Set AGE_2D_WINDOW to the PLAN-004 version of age-2d-window.exe.
    exit /b 1
)
set "PROJECT=%~dp0out\builder"
if not exist "%PROJECT%\project.json" (
    python -B "%~dp0tools\prepare_builder.py" --out "%PROJECT%"
    if errorlevel 1 exit /b 1
)
"%PLAYER%" --project "%PROJECT%" --window
exit /b %errorlevel%
