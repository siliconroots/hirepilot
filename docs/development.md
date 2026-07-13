# Local Development Setup Guide

This guide provides instructions to run and develop the **HirePilot** services directly on your host machine (outside Docker when preferred).

---

## Backend Development (FastAPI)

The backend uses Python 3.12+ and FastAPI.

### 1. Setup Python Environment
Navigate to the backend directory, create a virtual environment, and install dependencies:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Local Dev Environment
Create a local `.env` file inside the `backend` folder:
```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=hirepilot
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/hirepilot
REDIS_URL=redis://localhost:6379/0
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
APPLICATION_SUBMISSION_ENABLED=false
```
*Note: You can spin up just the database and redis dependencies using Docker:*
```bash
docker compose up -d db redis ollama
```

### 3. Running Backend REST API
Launch the FastAPI developer server with hot-reload enabled:
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Running Celery Workers
Start Celery workers to handle async background jobs (discovery and asset preparation):
```bash
celery -A app.workers.celery_app worker --loglevel=info
```

### 5. Running Tests
Run the pytest suite to verify parser, search, and graph models logic:
```bash
pytest
```

---

## Frontend Development (Next.js)

The frontend is a Next.js App Router application using TypeScript and Tailwind CSS.

### 1. Install Node Dependencies
Ensure Node.js 22+ is installed, then install node modules:
```bash
cd frontend
npm install
```

### 2. Running Dev Server
Start the Next.js local server with hot-reloading:
```bash
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) to access the dashboard.

### 3. Linting & Formatting
Verify code styling and rules compliance:
```bash
npm run lint
```

### 4. Building Production Bundle
Verify that there are no compilation or type-safety issues:
```bash
npm run build
```
