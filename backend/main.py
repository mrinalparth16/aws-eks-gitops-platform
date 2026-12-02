"""
DevOps Task Dashboard - FastAPI Backend
A simple REST API for managing tasks backed by PostgreSQL.
"""

import os
import logging
from contextlib import asynccontextmanager
from datetime import datetime

import psycopg2
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db_connection():
    """Return a new psycopg2 connection using environment variables."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "taskdb"),
        user=os.getenv("DB_USER", "taskuser"),
        password=os.getenv("DB_PASSWORD", "taskpassword"),
    )


def create_table():
    """Create the tasks table if it does not already exist."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id        SERIAL PRIMARY KEY,
                    title     VARCHAR(255) NOT NULL,
                    created_at TIMESTAMPTZ  DEFAULT NOW()
                );
                """
            )
        conn.commit()
        logger.info("tasks table is ready.")
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Application lifespan (startup / shutdown)
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup logic before the app begins serving requests."""
    logger.info("Starting up – creating database table if needed …")
    try:
        create_table()
    except Exception as exc:
        logger.error("Could not create table on startup: %s", exc)
    yield
    logger.info("Shutting down.")


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

app = FastAPI(
    title="DevOps Task Dashboard API",
    description="Simple task management API for demonstrating DevOps workflows.",
    version="1.0.0",
    lifespan=lifespan,
)

# Allow the React dev server and any container origin to reach the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class TaskCreate(BaseModel):
    title: str


class Task(BaseModel):
    id: int
    title: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", summary="API info")
def root():
    """Return basic API information."""
    return {
        "name": "DevOps Task Dashboard API",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/health", summary="Liveness probe")
def health():
    """Liveness check – the process is alive if this returns 200."""
    return {"status": "healthy"}


@app.get("/ready", summary="Readiness probe")
def ready():
    """
    Readiness check – verifies that the API can reach the database.
    Returns 503 if the database is not reachable.
    """
    try:
        conn = get_db_connection()
        conn.close()
        return {"status": "ready", "database": "connected"}
    except Exception as exc:
        logger.error("Readiness check failed: %s", exc)
        raise HTTPException(status_code=503, detail="Database not reachable")


@app.get("/tasks", response_model=list[Task], summary="List all tasks")
def get_tasks():
    """Return all tasks ordered by creation time (newest first)."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, created_at FROM tasks ORDER BY created_at DESC;")
            rows = cur.fetchall()
        conn.close()
        return [{"id": r[0], "title": r[1], "created_at": r[2]} for r in rows]
    except Exception as exc:
        logger.error("Failed to fetch tasks: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to fetch tasks")


@app.post("/tasks", response_model=Task, status_code=201, summary="Create a task")
def create_task(task: TaskCreate):
    """Create a new task and return it."""
    if not task.title.strip():
        raise HTTPException(status_code=400, detail="Task title must not be empty")
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, created_at;",
                (task.title.strip(),),
            )
            row = cur.fetchone()
        conn.commit()
        conn.close()
        return {"id": row[0], "title": row[1], "created_at": row[2]}
    except Exception as exc:
        logger.error("Failed to create task: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to create task")


@app.delete("/tasks/{task_id}", status_code=200, summary="Delete a task")
def delete_task(task_id: int):
    """Delete the task with the given ID. Returns 404 if not found."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s RETURNING id;", (task_id,))
            deleted = cur.fetchone()
        conn.commit()
        conn.close()
        if deleted is None:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
        return {"message": f"Task {task_id} deleted successfully"}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Failed to delete task %s: %s", task_id, exc)
        raise HTTPException(status_code=500, detail="Failed to delete task")
