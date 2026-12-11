@echo off
chcp 65001 >nul
title MP3 Cevirici
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 goto nopython

python -c "import yt_dlp, yt_dlp_ejs" >nul 2>nul
if not errorlevel 1 goto checkdeno
echo yt-dlp kuruluyor - sadece ilk seferde, biraz bekle...
python -m pip install -U -r requirements.txt
if errorlevel 1 goto fail

:checkdeno
where deno >nul 2>nul
if not errorlevel 1 goto run
if exist "%LOCALAPPDATA%\Microsoft\WinGet\Packages\DenoLand.Deno*" goto run
echo Deno kuruluyor - sadece ilk seferde...
winget install --id DenoLand.Deno -e --accept-source-agreements --accept-package-agreements
if errorlevel 1 goto fail

:run
start "" pythonw mp3_cevirici.pyw
goto end

:nopython
echo Python bulunamadi. https://www.python.org adresinden kurup tekrar dene.
goto fail

:fail
echo.
echo Bir hata oldu. Bu pencerenin ekran goruntusunu al.
pause

:end
