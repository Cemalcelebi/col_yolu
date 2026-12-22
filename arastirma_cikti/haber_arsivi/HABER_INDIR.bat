@echo off
chcp 65001 >nul
title HABER ARSIVI - KAPATMA
cd /d "%~dp0g19"
:basla
python g19_indir.py
if %errorlevel%==0 goto son
if %errorlevel%==2 goto son
if %errorlevel%==3 goto son
echo Hata oldu, 60 saniye sonra yeniden basliyor...
ping -n 61 127.0.0.1 >nul
goto basla
:son
echo.
echo Bitti ya da durdu. Bu pencereyi kapatabilirsin.
pause
