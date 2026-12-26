@echo off
rem One-step Windows setup: double-click this file. Everything stays in this folder.
rem Run it again at any time; finished downloads are kept.
setlocal
cd /d "%~dp0"
set "TOOLS=%CD%\.cache\tools"
set "UV_PYTHON_INSTALL_DIR=%CD%\.cache\python"
set "UV_NO_CACHE=1"
set "PY=%CD%\.venv\Scripts\python.exe"
if not exist "%TOOLS%" mkdir "%TOOLS%"

if exist "%TOOLS%\uv.exe" goto have_uv
echo Downloading uv, which installs Python
curl.exe -fL -o "%TOOLS%\uv.zip" https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-pc-windows-msvc.zip || goto failed
certutil -hashfile "%TOOLS%\uv.zip" SHA256 | findstr /i 4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f >nul || goto failed
tar.exe -xf "%TOOLS%\uv.zip" -C "%TOOLS%" || goto failed
del "%TOOLS%\uv.zip"
:have_uv

rem A .venv copied from a Mac has no Scripts folder, so it is replaced.
if not exist "%PY%" "%TOOLS%\uv.exe" venv --clear --managed-python --python 3.12 .venv || goto failed
"%TOOLS%\uv.exe" pip install --python "%PY%" -r requirements.txt || goto failed
"%PY%" -m kit.setup %* || goto failed

echo.
echo Ready. In a terminal in this folder:
echo   .venv\Scripts\python translate.py     to translate a book
echo   .venv\Scripts\python audiobook.py     to make an audiobook
pause
exit /b 0

:failed
echo.
echo Setup stopped. Fix the problem above, then run setup.bat again.
pause
exit /b 1
