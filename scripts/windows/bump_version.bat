@echo off
REM Bump version number in __init__.py and pyproject.toml
REM Usage: bump_version.bat major|minor|patch
REM Example: bump_version.bat patch  (0.1.0 -> 0.1.1)

setlocal enabledelayedexpansion

if "%~1"=="" (
    echo Usage: bump_version.bat major^|minor^|patch
    echo   major: 0.1.0 -^> 1.0.0
    echo   minor: 0.1.0 -^> 0.2.0
    echo   patch: 0.1.0 -^> 0.1.1
    exit /b 1
)

set "BUMP_TYPE=%~1"
if /i not "%BUMP_TYPE%"=="major" if /i not "%BUMP_TYPE%"=="minor" if /i not "%BUMP_TYPE%"=="patch" (
    echo ERROR: Invalid bump type. Use major, minor, or patch.
    exit /b 1
)

REM Read current version from __init__.py
set "INIT_FILE=src\windows_control_center\__init__.py"
set "CURRENT_VERSION="

for /f "tokens=2 delims==" %%a in ('findstr /C:"__version__" "%INIT_FILE%"') do (
    set "RAW=%%a"
    set "CURRENT_VERSION=!RAW: =!"
    set "CURRENT_VERSION=!CURRENT_VERSION:"=!"
    set "CURRENT_VERSION=!CURRENT_VERSION:'=!"
)

if "%CURRENT_VERSION%"=="" (
    echo ERROR: Could not read version from %INIT_FILE%
    exit /b 1

)

echo Current version: %CURRENT_VERSION%

REM Parse version parts
for /f "tokens=1,2,3 delims=." %%a in ("%CURRENT_VERSION%") do (
    set "V_MAJOR=%%a"
    set "V_MINOR=%%b"
    set "V_PATCH=%%c"
)

REM Bump
if /i "%BUMP_TYPE%"=="major" (
    set /a "V_MAJOR+=1"
    set "V_MINOR=0"
    set "V_PATCH=0"
) else if /i "%BUMP_TYPE%"=="minor" (
    set /a "V_MINOR+=1"
    set "V_PATCH=0"
) else if /i "%BUMP_TYPE%"=="patch" (
    set /a "V_PATCH+=1"
)

set "NEW_VERSION=%V_MAJOR%.%V_MINOR%.%V_PATCH%"
echo New version: %NEW_VERSION%

REM Update __init__.py
py -c "
import re, sys
path = r'%INIT_FILE%'
content = open(path, 'r', encoding='utf-8').read()
content = re.sub(r'__version__\s*=\s*['\''\"].*?['\''\"]', f'__version__ = ''%NEW_VERSION%''', content)
open(path, 'w', encoding='utf-8').write(content)
print(f'Updated {path}')
"
if !errorlevel! neq 0 (
    echo ERROR: Failed to update %INIT_FILE%
    exit /b 1
)

REM Update pyproject.toml
py -c "
import re
path = r'pyproject.toml'
content = open(path, 'r', encoding='utf-8').read()
content = re.sub(r'version\s*=\s*['\''\"].*?['\''\"]', f'version = ''%NEW_VERSION%''', content, count=1)
open(path, 'w', encoding='utf-8').write(content)
print(f'Updated {path}')
"
if !errorlevel! neq 0 (
    echo ERROR: Failed to update pyproject.toml
    exit /b 1
)

echo.
echo Version bumped: %CURRENT_VERSION% -^> %NEW_VERSION%
echo Files updated:
echo   %INIT_FILE%
echo   pyproject.toml

endlocal
