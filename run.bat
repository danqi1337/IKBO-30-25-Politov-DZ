@echo off
setlocal
set "PYTHONPATH=%~dp0src"
python -m conftrans %*
exit /b %errorlevel%
