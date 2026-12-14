@echo off
setlocal
cd /d "%~dp0"
set "envpy=%~dp0.venv\Scripts\python.exe"
if exist "%envpy%" goto deps
echo Pitwall - Yerel Python ortami hazirlaniyor...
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
echo Panel paketleri ilk kurulum icin indiriliyor...
"%envpy%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto fail
:ready
if /I "%~1"=="--check" goto check
if /I "%~1"=="--game" goto game
if /I "%~1"=="--demo" goto demo
if /I "%~1"=="--restart" goto restart
if /I "%~x1"==".pwl" goto replay
echo.
echo    PITWALL   /   F1 25
echo.
echo    1   Canli oyun   - UDP 20777
echo    2   Demo         - iki tur
echo    3   Restart demo - hatali ikinci turu yeniden sur
echo    4   Testleri calistir
echo.
echo    Kayit izlemek icin bir .pwl dosyasini Panel.cmd uzerine surukle.
choice /C 1234 /N /M "Secim [1-4] "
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
echo Hata. Python 3.10+, ilk kurulumda internet ve bos port gerekiyor. KULLANIM.md dosyasina bak.
if "%~1"=="" pause
exit /b 1
