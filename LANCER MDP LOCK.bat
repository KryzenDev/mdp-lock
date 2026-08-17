@echo off
title MDP Lock
cd /d "%~dp0"

if not exist "mdp_lock.py" (
    echo.
    echo   [X] Fichier mdp_lock.py introuvable.
    echo.
    echo   Ce lanceur doit rester dans le meme dossier que mdp_lock.py.
    echo   Si vous avez telecharge le ZIP, pensez a l'extraire avant
    echo   de lancer l'application.
    echo.
    pause
    exit /b 1
)

rem pythonw lance l'app sans laisser de fenetre de console ouverte
where pythonw.exe >nul 2>&1
if %errorlevel% equ 0 (
    start "" pythonw.exe "%~dp0mdp_lock.py"
    exit /b 0
)

where python.exe >nul 2>&1
if %errorlevel% equ 0 (
    start "" python.exe "%~dp0mdp_lock.py"
    exit /b 0
)

echo.
echo   [X] Python est introuvable sur cet ordinateur.
echo.
echo   MDP Lock a besoin de Python 3.8 ou plus recent.
echo   Il est gratuit et s'installe en deux minutes :
echo.
echo       https://www.python.org/downloads/
echo.
echo   IMPORTANT : pendant l'installation, cochez la case
echo   "Add python.exe to PATH" en bas de la premiere fenetre.
echo.
choice /c ON /n /m "   Ouvrir la page de telechargement maintenant ? [O/N] "
if errorlevel 2 exit /b 1
start "" "https://www.python.org/downloads/"
exit /b 1
