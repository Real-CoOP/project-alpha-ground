@echo off
setlocal
set "SRV=%~dp0server.py"
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>nul && (python -u "%SRV%" & exit /b)
py -3 -c "import sys" >nul 2>nul && (py -3 -u "%SRV%" & exit /b)
exit /b 1
