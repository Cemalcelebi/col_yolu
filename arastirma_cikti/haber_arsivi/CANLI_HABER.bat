@echo off
chcp 65001 >nul
title CANLI HABER - KAPATMA
cd /d "%~dp0canli"
:basla
python g20_canli.py
if %errorlevel%==0 goto son
if %errorlevel%==2 goto son
if %errorlevel%==3 goto son
echo Hata oldu, 60 saniye sonra yeniden basliyor...
ping -n 61 127.0.0.1 >nul
goto basla
:son
echo.
echo Durdu. Bu pencereyi kapatabilirsin.
pause
