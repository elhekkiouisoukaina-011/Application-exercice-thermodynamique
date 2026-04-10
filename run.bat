@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creation du environnement virtuel .venv ...
    py -3 -m venv .venv 2>nul || python -m venv .venv
    if errorlevel 1 ( echo ERREUR: Python introuvable. & pause & exit /b 1 )
)

echo Installation des dependances...
".venv\Scripts\python.exe" -m pip install -r requirements.txt -q
if errorlevel 1 ( echo ERREUR pip install & pause & exit /b 1 )

echo Verification de waitress...
".venv\Scripts\python.exe" -c "import waitress" 2>nul
if errorlevel 1 (
    echo Installation de waitress...
    ".venv\Scripts\python.exe" -m pip install waitress -q
)

echo Migration base de donnees...
".venv\Scripts\python.exe" migrate_db.py

echo.
echo ================================================
echo   PICthermo demarre sur http://127.0.0.1:5000
echo   Ouvrez ce lien dans votre navigateur
echo ================================================
echo.
".venv\Scripts\python.exe" app.py
pause