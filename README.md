# 🚀 DevOps Task Dashboard

A minimal but production-ready **three-tier web application** built to demonstrate
AWS DevOps, Kubernetes, CI/CD, and GitOps skills.

> **Goal:** Keep the application simple so the focus stays on infrastructure
> automation — not application complexity.

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│                   User Browser                  │
└───────────────────┬─────────────────────────────┘
                    │  HTTP :3000
┌───────────────────▼─────────────────────────────┐
│          Frontend  (React + nginx)              │
│          Container: taskui  · Port 3000         │
└───────────────────┬─────────────────────────────┘
                    │  HTTP :8000  (Docker network)
┌───────────────────▼─────────────────────────────┐
│          Backend  (Python FastAPI)              │
│          Container: taskapi · Port 8000         │
└───────────────────┬─────────────────────────────┘
                    │  TCP :5432  (Docker network)
┌───────────────────▼─────────────────────────────┐
│          Database  (PostgreSQL 16)              │
│          Container: taskdb  · Port 5432         │
│          Volume: taskdb_data (persistent)       │
└─────────────────────────────────────────────────┘
```

Each tier runs in its own Docker container on a shared bridge network (`taskapp_network`).
PostgreSQL data is stored in a named Docker volume so it survives container restarts.

---

## Technology Stack

| Layer    | Technology              | Version  |
|----------|-------------------------|----------|
| Frontend | React                   | 18       |
| Web server | nginx                 | 1.27     |
| Backend  | Python FastAPI          | 0.111    |
| ASGI server | uvicorn              | 0.29     |
| Database | PostgreSQL              | 16       |
| Containers | Docker + Compose      | latest   |

---

## Project Structure

```
devops-task-dashboard/
├── backend/
│   ├── Dockerfile          ← Container image for the API
│   ├── main.py             ← FastAPI application (all routes)
│   ├── requirements.txt    ← Python dependencies
│   └── tests/
│       ├── conftest.py     ← pytest path setup
│       └── test_main.py    ← Unit tests (no real DB needed)
├── frontend/
│   ├── Dockerfile          ← Multi-stage build (React → nginx)
│   ├── nginx.conf          ← nginx SPA routing config
│   ├── package.json
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── index.js
│       ├── index.css
│       ├── App.js          ← Main React component
│       └── App.css
├── docker-compose.yml      ← Orchestrates all three containers locally
├── .env.example            ← Template — copy to .env before running
├── .gitignore
└── README.md
```

---

## Prerequisites

Install these tools before continuing:

| Tool            | Minimum version | Download |
|-----------------|-----------------|----------|
| Docker Desktop  | 24+             | https://docs.docker.com/get-docker/ |
| Docker Compose  | 2.x (bundled)   | included with Docker Desktop |
| Git             | any             | https://git-scm.com/ |

> **Python and Node.js are NOT needed** on your machine — they run inside Docker.

---

## Running Locally (Docker Compose)

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd devops-task-dashboard
```

### 2. Create your environment file

```bash
# Copy the example and open it in any text editor
cp .env.example .env
```

The defaults in `.env.example` work for local development as-is.
You only need to change them for production.

### 3. Build and start all containers

```bash
docker compose up --build
```

The first run downloads base images and installs dependencies — this takes a few
minutes. Subsequent runs use the Docker layer cache and start much faster.

You will see log lines from all three services:
- `taskdb`  — PostgreSQL is ready
- `taskapi` — FastAPI / uvicorn is listening
- `taskui`  — nginx is serving the React build

### 4. Open the application

| Service    | URL                       |
|------------|---------------------------|
| Frontend   | http://localhost:3000     |
| Backend API| http://localhost:8000     |
| API docs   | http://localhost:8000/docs |

### 5. Run in the background (detached mode)

```bash
docker compose up --build -d
```

Check logs at any time:

```bash
docker compose logs -f            # all services
docker compose logs -f backend    # backend only
```

---

## API Endpoints

| Method | Path              | Description                        |
|--------|-------------------|------------------------------------|
| GET    | `/`               | API info (name, version, status)   |
| GET    | `/health`         | Liveness probe — always 200        |
| GET    | `/ready`          | Readiness probe — checks DB        |
| GET    | `/tasks`          | Return all tasks (JSON array)      |
| POST   | `/tasks`          | Create a task `{"title": "..."}` → 201 |
| DELETE | `/tasks/{id}`     | Delete task by ID → 200 or 404     |

### Interactive API docs

FastAPI generates automatic documentation:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:**       http://localhost:8000/redoc

### Example curl commands

```bash
# List tasks
curl http://localhost:8000/tasks

# Create a task
curl -X POST http://localhost:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Set up Terraform for EKS"}'

# Delete task with ID 1
curl -X DELETE http://localhost:8000/tasks/1

# Check readiness (DB connectivity)
curl http://localhost:8000/ready
```

---

## Running the Backend Unit Tests

The tests mock the database layer — no running PostgreSQL needed.

```bash
# Option A: inside a Docker container (no local Python required)
docker compose run --rm backend sh -c "pip install -r requirements.txt -q && pytest tests/ -v"

# Option B: on your local machine (requires Python 3.11+)
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

Expected output:

```
tests/test_main.py::TestRoot::test_returns_200          PASSED
tests/test_main.py::TestRoot::test_contains_name        PASSED
tests/test_main.py::TestHealth::test_returns_200        PASSED
...
========== 15 passed in Xs ==========
```

---

## Stopping and Cleaning Up

```bash
# Stop containers (data is preserved)
docker compose down

# Stop containers AND remove the database volume (deletes all tasks)
docker compose down -v

# Remove all built images as well
docker compose down -v --rmi all
```

---

## Environment Variables Reference

| Variable            | Default                    | Description                                   |
|---------------------|----------------------------|-----------------------------------------------|
| `DB_NAME`           | `taskdb`                   | PostgreSQL database name                      |
| `DB_USER`           | `taskuser`                 | PostgreSQL username                           |
| `DB_PASSWORD`       | `change_me_before_production` | PostgreSQL password                       |
| `REACT_APP_API_URL` | `http://localhost:8000`    | Backend URL as seen from the **browser**      |

> `REACT_APP_API_URL` is baked into the React bundle at build time.
> Change it and rebuild (`docker compose up --build`) when the backend URL changes.

---

## What Comes Next (DevOps Roadmap)

This application is intentionally simple so you can focus on these layers:

1. **Containerization** ✅ — Docker + Docker Compose (done)
2. **CI/CD** — Jenkins pipeline: lint → test → build images → push to Amazon ECR
3. **Infrastructure as Code** — Terraform to provision AWS EKS, VPC, RDS, ECR
4. **Kubernetes** — Helm charts for frontend, backend, and PostgreSQL
5. **GitOps** — Argo CD watches the Helm chart repo and auto-deploys on change
6. **Observability** — Prometheus + Grafana, CloudWatch logs

---

## License

MIT — free to use for portfolio and learning purposes.
