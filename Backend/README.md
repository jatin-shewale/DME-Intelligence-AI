# DME Intelligence AI Backend

Human-supervised FastAPI backend for DME document, policy and workflow intelligence.

For the complete local-first setup, API-key locations, Docker setup and paid-provider
configuration, see [SETUP.md](SETUP.md).

## Local setup (Windows PowerShell)

```powershell
cd D:\DME\Backend
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
.\start-local.ps1
```

The default development database is SQLite. It is suitable only for local development and tests.

Seeded demo login: `admin@example.test` / `DemoPassword123!`

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

API: http://localhost:8000/docs

PostgreSQL, Redis, Qdrant and MinIO are started by Compose. Run migrations before production:

```powershell
$env:DATABASE_URL="postgresql+psycopg://dme:dme@localhost:5432/dme"
alembic upgrade head
```

## Synthetic data

Synthetic fixtures are explicitly marked `SYNTHETIC_DEVELOPMENT_FIXTURE_NOT_OFFICIAL_POLICY` and cannot be verified or published as production payer policy.

```powershell
python -m app.scripts.seed_demo_data
python -m app.scripts.load_reference_data
```

The demo seed creates:

- 25 synthetic patients
- 10 synthetic providers
- 30 synthetic DME cases
- 50 synthetic document metadata entries
- 5 synthetic clinical evidence records
- 4 synthetic payer-plan relationships
- 10 synthetic equipment catalog entries
- 5 synthetic diagnosis codes
- 3 prominent mock policy fixtures

Every seeded entity is fictional and every policy is marked
`SYNTHETIC_DEVELOPMENT_FIXTURE_NOT_OFFICIAL_POLICY`. Synthetic policies are
excluded from production assessment searches and cannot be published through
the API.

## Tests

```powershell
pytest -q
```

## Safety

This system is not a medical decision system and is not represented as HIPAA compliant or as a coverage determination. Cloud OCR/LLM providers are disabled unless selected and configured.
