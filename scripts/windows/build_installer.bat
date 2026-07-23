@echo off
REM Build Windows Control Center installer using Inno Setup
REM Prerequisites: Inno Setup 6.3+ installed (https://jrsoftware.org/isdl.php)
REM Usage: build_installer.bat

setlocal enabledelayedexpansion

echo ============================================
echo  Windows Control Center - Installer Build
echo ============================================
echo.

REM Check Inno Setup compiler is available
where iscc >nul 2>&1
if %errorlevel% neq 0 (
    REM Try default install location
    set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    if not exist "!ISCC!" (
        echo ERROR: Inno Setup compiler (iscc.exe) not found.
        echo Install from: https://jrsoftware.org/isdl.php
        echo Or add ISCC.exe to your PATH.
        exit /b 1
    )
) else (
    set "ISCC=iscc"
)

REM Check that the dist folder exists
if not exist "dist\WindowsControlCenter\WindowsControlCenter.exe" (
    echo ERROR: Build not found at dist\WindowsControlCenter\WindowsControlCenter.exe
    echo Run build.bat first.
    exit /b 1
)

REM Clean previous installer output
if exist installer\Output rmdir /s /q installer\Output

REM Build installer
echo Compiling installer...
"!ISCC!" installer\wcc_setup.iss
if !errorlevel! neq 0 (
    echo.
    echo ERROR: Installer build failed. Check output above.
    exit /b 1
)

echo.
echo ============================================
echo  Installer built: installer\Output\
echo ============================================

endlocal
