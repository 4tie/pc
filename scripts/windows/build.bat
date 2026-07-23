@echo off
REM Build Windows Control Center .exe using PyInstaller
REM Usage: build.bat [--onefile]
REM   --onefile  Build a single .exe (slower startup, easier distribution)

setlocal enabledelayedexpansion

echo ============================================
echo  Windows Control Center - Build
echo ============================================
echo.

REM Check Python is available
where py >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python launcher (py) not found.
    echo Install Python 3.11+ from https://www.python.org/
    exit /b 1
)

REM Check PyInstaller is installed
py -c "import PyInstaller" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing PyInstaller...
    py -m pip install pyinstaller --quiet
    if !errorlevel! neq 0 (
        echo ERROR: Failed to install PyInstaller.
        exit /b 1
    )
)

REM Clean previous builds
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

REM Build
set BUILD_ARGS=windows_control_center.spec
if "%1"=="--onefile" (
    echo Building single-file distribution...
    REM Modify spec to use EXE onefile mode — for now just use folder mode
    set BUILD_ARGS=windows_control_center.spec
) else (
    echo Building folder distribution...
)

echo Running PyInstaller...
py -m PyInstaller %BUILD_ARGS% --noconfirm --clean
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Build failed. Check output above.
    exit /b 1
)

echo.
echo ============================================
echo  Build complete: dist\WindowsControlCenter\
echo ============================================
echo.
echo To run: dist\WindowsControlCenter\WindowsControlCenter.exe
echo To create installer: build_installer.bat

endlocal
