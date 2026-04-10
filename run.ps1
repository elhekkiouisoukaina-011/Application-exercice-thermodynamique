Set-Location $PSScriptRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Création du venv..."
    py -3 -m venv .venv
    if ($LASTEXITCODE -ne 0) { Write-Error "Python introuvable."; exit 1 }
}

Write-Host "Installation des dépendances..."
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -q
if ($LASTEXITCODE -ne 0) { Write-Error "Erreur pip install"; exit 1 }

Write-Host "Migration DB..."
.\.venv\Scripts\python.exe migrate_db.py

Write-Host "Démarrage PICthermo..."
.\.venv\Scripts\python.exe app.py