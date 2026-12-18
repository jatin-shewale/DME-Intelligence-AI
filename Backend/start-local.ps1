$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv")) {
    py -3.12 -m venv .venv
}

. .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

# This starter is intentionally local-first even if an older .env selects PostgreSQL.
$env:DATABASE_URL = "sqlite:///./dme.db"
python -m app.scripts.seed_demo_data --local
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
