@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    where py >nul 2>&1
    if errorlevel 1 (
        python -m venv .venv
    ) else (
        py -3 -m venv .venv
    )
    if errorlevel 1 goto gagal
)
".venv\Scripts\python.exe" -c "from cryptography.hazmat.primitives.ciphers.aead import AESGCM" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto gagal
)
".venv\Scripts\python.exe" menu-imoetz.py
if errorlevel 1 goto gagal
exit /b 0
:gagal
echo Periksa Python 3.10+, koneksi internet saat instalasi, dan izin folder hasil ekstraksi.
pause
exit /b 1
