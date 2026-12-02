"""
Unit tests for the DevOps Task Dashboard backend.

The tests use FastAPI's TestClient together with pytest-mock to patch
the database layer, so no real PostgreSQL instance is required.
"""

import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from datetime import datetime, timezone

# Import the app AFTER any potential env var setup
from main import app

client = TestClient(app)

# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

SAMPLE_TASK = {
    "id": 1,
    "title": "Deploy to Kubernetes",
    "created_at": datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc),
}


def _make_conn_mock(fetchone=None, fetchall=None):
    """Build a minimal psycopg2 connection mock."""
    cursor_mock = MagicMock()
    cursor_mock.__enter__ = lambda s: cursor_mock
    cursor_mock.__exit__ = MagicMock(return_value=False)
    cursor_mock.fetchone.return_value = fetchone
    cursor_mock.fetchall.return_value = fetchall or []

    conn_mock = MagicMock()
    conn_mock.cursor.return_value = cursor_mock
    return conn_mock


# ---------------------------------------------------------------------------
# /  –  root
# ---------------------------------------------------------------------------

class TestRoot:
    def test_returns_200(self):
        response = client.get("/")
        assert response.status_code == 200

    def test_contains_name(self):
        data = client.get("/").json()
        assert "DevOps Task Dashboard API" in data["name"]

    def test_contains_version(self):
        data = client.get("/").json()
        assert "version" in data


# ---------------------------------------------------------------------------
# /health  –  liveness
# ---------------------------------------------------------------------------

class TestHealth:
    def test_returns_200(self):
        assert client.get("/health").status_code == 200

    def test_status_healthy(self):
        assert client.get("/health").json()["status"] == "healthy"


# ---------------------------------------------------------------------------
# /ready  –  readiness
# ---------------------------------------------------------------------------

class TestReady:
    @patch("main.get_db_connection")
    def test_returns_ready_when_db_ok(self, mock_conn):
        mock_conn.return_value = _make_conn_mock()
        response = client.get("/ready")
        assert response.status_code == 200
        assert response.json()["status"] == "ready"

    @patch("main.get_db_connection")
    def test_returns_503_when_db_down(self, mock_conn):
        mock_conn.side_effect = Exception("connection refused")
        response = client.get("/ready")
        assert response.status_code == 503


# ---------------------------------------------------------------------------
# GET /tasks
# ---------------------------------------------------------------------------

class TestGetTasks:
    @patch("main.get_db_connection")
    def test_returns_empty_list(self, mock_conn):
        mock_conn.return_value = _make_conn_mock(fetchall=[])
        response = client.get("/tasks")
        assert response.status_code == 200
        assert response.json() == []

    @patch("main.get_db_connection")
    def test_returns_task_list(self, mock_conn):
        row = (SAMPLE_TASK["id"], SAMPLE_TASK["title"], SAMPLE_TASK["created_at"])
        mock_conn.return_value = _make_conn_mock(fetchall=[row])
        response = client.get("/tasks")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == SAMPLE_TASK["title"]

    @patch("main.get_db_connection")
    def test_returns_500_on_db_error(self, mock_conn):
        mock_conn.side_effect = Exception("db error")
        response = client.get("/tasks")
        assert response.status_code == 500


# ---------------------------------------------------------------------------
# POST /tasks
# ---------------------------------------------------------------------------

class TestCreateTask:
    @patch("main.get_db_connection")
    def test_creates_task(self, mock_conn):
        row = (SAMPLE_TASK["id"], SAMPLE_TASK["title"], SAMPLE_TASK["created_at"])
        mock_conn.return_value = _make_conn_mock(fetchone=row)
        response = client.post("/tasks", json={"title": SAMPLE_TASK["title"]})
        assert response.status_code == 201
        assert response.json()["title"] == SAMPLE_TASK["title"]

    def test_rejects_empty_title(self):
        response = client.post("/tasks", json={"title": "   "})
        assert response.status_code == 400

    def test_rejects_missing_title(self):
        response = client.post("/tasks", json={})
        assert response.status_code == 422

    @patch("main.get_db_connection")
    def test_returns_500_on_db_error(self, mock_conn):
        mock_conn.side_effect = Exception("db error")
        response = client.post("/tasks", json={"title": "Test"})
        assert response.status_code == 500


# ---------------------------------------------------------------------------
# DELETE /tasks/{id}
# ---------------------------------------------------------------------------

class TestDeleteTask:
    @patch("main.get_db_connection")
    def test_deletes_existing_task(self, mock_conn):
        mock_conn.return_value = _make_conn_mock(fetchone=(1,))
        response = client.delete("/tasks/1")
        assert response.status_code == 200
        assert "deleted" in response.json()["message"]

    @patch("main.get_db_connection")
    def test_returns_404_for_missing_task(self, mock_conn):
        mock_conn.return_value = _make_conn_mock(fetchone=None)
        response = client.delete("/tasks/999")
        assert response.status_code == 404

    @patch("main.get_db_connection")
    def test_returns_500_on_db_error(self, mock_conn):
        mock_conn.side_effect = Exception("db error")
        response = client.delete("/tasks/1")
        assert response.status_code == 500
