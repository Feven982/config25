@echo off
setlocal
cd /d "%~dp0"
if exist ".deps\lark" set "PYTHONPATH=%CD%\.deps;%PYTHONPATH%"
if not defined CONFIG_PYTHON set "CONFIG_PYTHON=python"
if exist ".venv\Scripts\python.exe" set "CONFIG_PYTHON=.venv\Scripts\python.exe"
if exist "local.bat" call local.bat
if /i "%~1"=="test" goto tests
"%CONFIG_PYTHON%" -m src %*
exit /b %errorlevel%
:tests
"%CONFIG_PYTHON%" -m unittest discover -s tests -v
exit /b %errorlevel%
