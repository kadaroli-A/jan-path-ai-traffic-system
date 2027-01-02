@echo off
setlocal
cd /d "%~dp0"
if exist "%~dp0JANPATH_LOCAL_CONFIG.cmd" call "%~dp0JANPATH_LOCAL_CONFIG.cmd"
set "PY=%JANPATH_PYTHON%"
if not defined PY if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
if not defined PY if exist "%USERPROFILE%\.janpath-yolo-venv\Scripts\python.exe" set "PY=%USERPROFILE%\.janpath-yolo-venv\Scripts\python.exe"
if not defined PY (echo Install the Python environment in README.md first. & exit /b 1)
if not exist "%PY%" (echo JAN-PATH Python environment missing. & exit /b 1)
set "PYTHONDONTWRITEBYTECODE=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
if not defined YOLO_CONFIG_DIR set "YOLO_CONFIG_DIR=%LOCALAPPDATA%\JANPATH\YOLO"
if not defined MPLCONFIGDIR set "MPLCONFIGDIR=%LOCALAPPDATA%\JANPATH\matplotlib"
set "YOLO_AUTOINSTALL=false"
if not defined JANPATH_OFFLINE_TTS_EXECUTABLE for /f "delims=" %%P in ('where espeak-ng.exe 2^>nul') do if not defined JANPATH_OFFLINE_TTS_EXECUTABLE set "JANPATH_OFFLINE_TTS_EXECUTABLE=%%P"
echo Open the localhost URL printed by Uvicorn once it is ready.
"%PY%" -B scripts\run_local_yolo.py %*
endlocal
