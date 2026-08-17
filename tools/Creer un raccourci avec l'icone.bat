@echo off
title MDP Lock - creation du raccourci
cd /d "%~dp0"

echo.
echo   Creation du raccourci "MDP Lock.lnk" avec le logo en icone...
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0creer_raccourci.ps1"

if %errorlevel% neq 0 (
    echo.
    echo   [X] La creation a echoue. Python est-il bien installe ?
)

echo.
echo   Vous pouvez copier ce raccourci sur le Bureau,
echo   ou l'epingler au menu Demarrer.
echo.
pause
