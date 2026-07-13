# System Design Guide

This guide describes the system design, endpoints, and architectural components of **HirePilot**.

---

## Service Architecture Overview

HirePilot uses a local-first service design consisting of the following containers:

```mermaid
graph TD
    User[Web Browser] -->|Port 3000| FE[Next.js Frontend]
    User -->|Port 8000| BE[FastAPI Backend]
    FE -->|API Calls| BE
    BE -->|Broker / Result| Redis[(Redis)]
    BE -->|Query / Save| DB[(PostgreSQL)]
    Worker[Celery Workers] -->|Poll / Execute| Redis
    Worker -->|Write State| DB
    BE -->|Inference| Ollama[Ollama LLM]
    Worker -->|Inference| Ollama
```

---

## Database Schema (PostgreSQL)

The core data entities are defined via SQLAlchemy in `backend/app/models/entities.py`. The primary models include:

### 1. `Profile` & `CareerGraph`
Stores the candidate's career data parsed from the resume.
- **`Profile`**: Primary details (name, email, current title, salary target, location preferences).
- **`CareerGraphNode`**: Represents a specific entity in the Career Knowledge Graph (e.g., a Skill, a Past Job Role, or a project).
- **`CareerGraphEdge`**: Represents relationships between nodes with confidence scores (e.g., "Python" node is linked to "Backend Developer" past role).

### 2. `Job`
Stores discovered opportunities fetched by scraper adapters.
- **`id`**: Unique identifier.
- **`title`**, **`company`**, **`location`**, **`description`**: Core job details.
- **`source`**: The origin platform (e.g., `LinkedIn`, `Greenhouse`).
- **`match_score`**: The computed match score (0-100).
- **`status`**: Current workflow step (`discovered`, `shortlisted`, `applied`, `archived`).

### 3. `Application` & `Asset`
Manages the preparation and status of active applications.
- **`Application`**: Maps a `Profile` to a specific `Job`.
- **`Asset`**: Stores generated files (Tailored Resumes, Cover Letters, Outreach Messages) linked to the application.

---

## FastAPI REST API Endpoints

The API is structured modularly under `backend/app/api/`:

### `/api/v1/profile`
- `POST /upload`: Uploads a raw resume (PDF/DOCX/TXT/Markdown) and returns a parsed schema.
- `GET /`: Retrieves the current active profile.
- `PUT /`: Updates profile details and onboarding preferences.

### `/api/v1/jobs`
- `GET /`: Retrieves discovered jobs with filtering (status, location, match score threshold).
- `POST /discover`: Triggers background Celery discovery tasks.
- `PUT /{job_id}/status`: Updates the job state (`shortlisted`, `archived`, etc.).

### `/api/v1/applications`
- `POST /prepare/{job_id}`: Launches background tasks to tailer assets (resume, cover letter, outreach).
- `GET /{application_id}/assets`: Retrieves the generated files.
- `POST /{application_id}/submit`: Mock/manual submission status update (governed by the safety gate).

---

## Celery Task Infrastructure

Celery handles all long-running asynchronous workflows, keeping the FastAPI main thread highly responsive.

1. **`discover_jobs_task`**: Spawns multiple sub-tasks running job source adapters in parallel to query active boards.
2. **`prepare_application_task`**: Executes LLM pipelines via Ollama/OpenAI to:
   - Extract job requirement nodes.
   - Run the Evidence Engine to match requirement nodes against candidate profile nodes.
   - Generate tailored PDF resumes, custom cover letters, and personalized outreach drafts.
