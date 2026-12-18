# DME Backend - Local and Paid Provider Setup

## 1. Local setup

Local mode requires no API key or paid service.

### Windows prerequisites

- Python 3.12: https://www.python.org/downloads/
- Git
- Docker Desktop only for PostgreSQL, Redis, Qdrant or MinIO
- Tesseract OCR for scanned-image OCR: https://github.com/tesseract-ocr/tesseract

Optional Ollama:

- Download: https://ollama.com/download/windows
- Pull a small CPU model: `ollama pull qwen2.5:3b`
- Default URL: `http://localhost:11434`
- Keep Ollama running during case analysis. Set `LLM_PROVIDER=local` and `LOCAL_LLM_MODEL=qwen2.5:3b` in `.env`.

Case analysis requires the configured LLM. If Ollama is unavailable, execution fails visibly; no mock AI response is substituted. Cloud LLM processing of uploaded records is blocked unless `ALLOW_CLOUD_PHI_PROCESSING=true` is explicitly enabled after organizational approval.

### Create the environment

```powershell
cd D:\DME\Backend
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Local defaults use SQLite and filesystem storage. Documents are parsed using PyMuPDF, python-docx, UTF-8 parsing and Tesseract for scanned documents. Cloud OCR and cloud LLM providers are not enabled by default.

### Create mock data and start

```powershell
.\start-local.ps1
```

Open:

- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health: http://127.0.0.1:8000/api/v1/health

Never use real patient data in local development.

The local starter explicitly selects SQLite before it seeds and starts the API. If starting the commands manually, use one PowerShell session and set the database URL for both:

```powershell
$env:DATABASE_URL = "sqlite:///./dme.db"
python -m app.scripts.seed_demo_data --local
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Seeded demo login: `admin@example.test` / `DemoPassword123!`

## 2. First API workflow

Register:

```text
POST /api/v1/auth/register
```

```json
{
  "organization_name": "Local Demo DME",
  "organization_slug": "local-demo",
  "email": "admin@example.test",
  "password": "DemoPassword123!",
  "full_name": "Local Administrator"
}
```

Login through `POST /api/v1/auth/login`, then send:

```text
Authorization: Bearer <access_token>
```

The seed script also creates the synthetic organization and `admin@example.test`.

For actual case processing, create a case, upload real source documents and wait for OCR/parsing to finish, then start the case workflow. Synthetic seed documents and policy fixtures are excluded from workflow evidence and authoritative policy retrieval.

### Live workflow behavior and current limits

- PDFs, scanned PDF pages, common image files, DOCX and UTF-8 text are parsed locally. Scanned pages and images require Tesseract installed and available on `PATH`.
- The selected LLM extracts document facts and evidence; source quotes are checked against the exact document page before they are saved. Reported model confidence is not calibrated.
- Only organization-scoped, verified/published, non-synthetic policy records are used. If no applicable policy is found, the workflow reports insufficient policy evidence and routes the case for human review; it does not determine coverage.
- The frontend polls persisted workflow status, but execution currently uses in-process FastAPI background tasks. It is not a durable/distributed production queue; restarting the API can interrupt active work.
- Azure Document Intelligence, Mistral OCR, Cohere reranking and durable Redis/Celery workflow dispatch are not implemented in this version. Selecting an unsupported OCR provider fails explicitly rather than silently falling back.

## 3. Docker local services

```powershell
Copy-Item .env.example .env
docker compose up --build
```

This starts:

- API: http://127.0.0.1:8000
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`
- Qdrant: http://127.0.0.1:6333/dashboard
- MinIO API: http://127.0.0.1:9000
- MinIO Console: http://127.0.0.1:9001

Before PostgreSQL deployment:

```powershell
$env:DATABASE_URL="postgresql+psycopg://dme:dme@localhost:5432/dme"
alembic upgrade head
```

## 4. Paid providers: add later

Leave all keys blank for local development.

### OpenAI

- Obtain a key from https://platform.openai.com/api-keys
- Configure:

```text
LLM_PROVIDER=openai
OPENAI_API_KEY=<key>
OPENAI_MODEL=<model-enabled-for-your-account>
```

### Gemini

- Obtain a key from https://aistudio.google.com/app/apikey
- Configure:

```text
LLM_PROVIDER=gemini
GEMINI_API_KEY=<key>
GEMINI_MODEL=<enabled-model-name>
```

### Azure Document Intelligence

- Create a resource in https://portal.azure.com/
- Under the resource, open **Keys and Endpoint**
- Configure:

```text
OCR_PROVIDER=azure
AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=https://<resource>.cognitiveservices.azure.com/
AZURE_DOCUMENT_INTELLIGENCE_KEY=<key>
```

### Mistral OCR

- Obtain credentials from https://console.mistral.ai/
- Configure:

```text
OCR_PROVIDER=mistral
MISTRAL_API_KEY=<key>
MISTRAL_OCR_MODEL=<configured-model-name>
```

### Cohere reranking

- Obtain an API key from https://dashboard.cohere.com/api-keys
- Configure:

```text
RERANKER_PROVIDER=cohere
COHERE_API_KEY=<key>
COHERE_RERANK_MODEL=<rerank-model-name>
```

### AWS S3

- Create an S3 bucket: https://console.aws.amazon.com/s3/
- Create IAM credentials: https://console.aws.amazon.com/iam/
- Grant least-privilege access only to this bucket
- Configure:

```text
STORAGE_PROVIDER=s3
AWS_REGION=us-east-1
AWS_S3_BUCKET=<bucket-name>
AWS_ACCESS_KEY_ID=<access-key>
AWS_SECRET_ACCESS_KEY=<secret-key>
```

### MinIO

The Docker Compose `dmeadmin` credentials are development-only. Change them before use outside local development.

```text
STORAGE_PROVIDER=minio
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=dmeadmin
MINIO_SECRET_KEY=<development-secret>
```

Cloud providers are opt-in. The backend does not silently fall back from a configured cloud provider to another provider or send documents to cloud OCR automatically.

## 5. Run tests

```powershell
pytest -q
```

For a dependency-only environment check:

```powershell
python -m pip check
python -m compileall -q app tests alembic
```

## 6. Security

- Never commit `.env`.
- Never commit provider keys or AWS credentials.
- Never place real patient data in local development.
- Generate a different `APP_SECRET_KEY` for every environment.
- Use HTTPS and a secrets manager for staging or production.
- Rotate a key immediately if it appears in source control or logs.
