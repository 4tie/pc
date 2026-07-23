@echo off
REM Full build: .exe + installer
REM Usage: build_full.bat

echo ============================================
echo  Windows Control Center - Full Build
echo ============================================
echo.

call "%~dp0build.bat"
if %errorlevel% neq 0 exit /b 1

echo.
echo --------------------------------------------
echo.

call "%~dp0build_installer.bat"
if %errorlevel% neq 0 exit /b 1

echo.
echo ============================================
echo  Full build complete!
echo  .exe:     dist\WindowsControlCenter\
echo  Installer: installer\Output\
echo ============================================
