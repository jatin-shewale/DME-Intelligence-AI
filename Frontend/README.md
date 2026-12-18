# DME Intelligence AI Frontend

React + Vite JSX frontend for the FastAPI backend.

## Local setup

```powershell
cd D:\DME\Frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://127.0.0.1:5173.

The default API URL is `http://127.0.0.1:8000`.

## Docker

The frontend is served by Nginx and proxies `/api` to the FastAPI container.
