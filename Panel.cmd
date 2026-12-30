@echo off
setlocal
cd /d "%~dp0"
set "envpy=%~dp0.venv\Scripts\python.exe"
if exist "%envpy%" goto deps
echo Pitwall - Setting up the local Python environment...
set "basepy=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%basepy%" set "basepy=%USERPROFILE%\AppData\Local\Programs\Python\Python312\python.exe"
if exist "%basepy%" "%basepy%" -m venv .venv
if exist "%envpy%" goto deps
py -3 -m venv .venv
if not exist "%envpy%" python -m venv .venv
if not exist "%envpy%" goto fail
:deps
"%envpy%" -B -c "import fastapi, uvicorn, websockets" 2>nul
if not errorlevel 1 goto ready
echo Downloading dependencies for the first run...
"%envpy%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto fail
:ready
if /I "%~1"=="--library" goto library
if /I "%~1"=="--monza" goto monza
if /I "%~1"=="--check" goto check
if /I "%~1"=="--game" goto game
if /I "%~1"=="--demo" goto demo
if /I "%~1"=="--restart" goto restart
if /I "%~x1"==".pwl" goto replay
echo.
echo    PITWALL   /   F1 25
echo.
echo    1   Live game    - UDP 20777
echo    2   Demo         - two laps
echo    3   Restart demo - retry lap two
echo    4   Run tests
echo    5   Monza demo   - compare with the 2025 race fastest lap
echo    6   Session library - browse saved laps offline
echo.
echo    Drag a .pwl file onto Panel.cmd to replay a recording.
choice /C 123456 /N /M "Choose [1-6] "
if errorlevel 6 goto library
if errorlevel 5 goto monza
if errorlevel 4 goto check
if errorlevel 3 goto restart
if errorlevel 2 goto demo
if errorlevel 1 goto game
exit /b
:game
"%envpy%" -B -X utf8 hud.py --open
goto end
:demo
"%envpy%" -B -X utf8 hud.py --open --demo
goto end
:restart
"%envpy%" -B -X utf8 hud.py --open --replay ornekler\restart.pwl
goto end
:monza
"%envpy%" -B -X utf8 hud.py --open --replay ornekler\monza.pwl
goto end
:library
"%envpy%" -B -X utf8 hud.py --open --library
goto end
:replay
"%envpy%" -B -X utf8 hud.py --open --replay "%~f1"
goto end
:check
"%envpy%" -B -X utf8 check.py
if errorlevel 1 goto fail
if "%~1"=="" pause
exit /b 0
:end
if not errorlevel 1 exit /b 0
:fail
echo Error. Check Python 3.10+, internet access on first run and available ports. See KULLANIM.md.
if "%~1"=="" pause
exit /b 1
