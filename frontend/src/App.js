import React, { useState, useEffect, useCallback } from 'react';
import './App.css';

// The backend URL is injected at build-time via an environment variable.
// In Docker Compose the React container sets REACT_APP_API_URL to the
// backend service address.  Fallback to localhost for local `npm start`.
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// ---------------------------------------------------------------------------
// Small reusable components
// ---------------------------------------------------------------------------

function StatusBadge({ label, status }) {
  const ok = status === 'ok';
  return (
    <div className="status-badge">
      <span className={`dot ${ok ? 'dot-green' : 'dot-red'}`} />
      <span className="status-label">{label}</span>
      <span className={`status-value ${ok ? 'text-green' : 'text-red'}`}>
        {ok ? 'Connected' : 'Unavailable'}
      </span>
    </div>
  );
}

function TaskItem({ task, onDelete, deleting }) {
  const date = new Date(task.created_at).toLocaleString();
  return (
    <li className="task-item">
      <div className="task-info">
        <span className="task-title">{task.title}</span>
        <span className="task-date">{date}</span>
      </div>
      <button
        className="btn btn-delete"
        onClick={() => onDelete(task.id)}
        disabled={deleting === task.id}
        aria-label={`Delete task: ${task.title}`}
      >
        {deleting === task.id ? '…' : '✕'}
      </button>
    </li>
  );
}

// ---------------------------------------------------------------------------
// Main App
// ---------------------------------------------------------------------------

export default function App() {
  const [tasks, setTasks]           = useState([]);
  const [newTitle, setNewTitle]     = useState('');
  const [loading, setLoading]       = useState(true);
  const [adding, setAdding]         = useState(false);
  const [deleting, setDeleting]     = useState(null);
  const [error, setError]           = useState('');
  const [apiStatus, setApiStatus]   = useState('checking');
  const [dbStatus, setDbStatus]     = useState('checking');

  // ---- fetch statuses -------------------------------------------------------
  const checkStatuses = useCallback(async () => {
    // Liveness
    try {
      const r = await fetch(`${API_URL}/health`);
      setApiStatus(r.ok ? 'ok' : 'error');
    } catch {
      setApiStatus('error');
    }
    // Readiness (includes DB check)
    try {
      const r = await fetch(`${API_URL}/ready`);
      setDbStatus(r.ok ? 'ok' : 'error');
    } catch {
      setDbStatus('error');
    }
  }, []);

  // ---- fetch tasks ----------------------------------------------------------
  const fetchTasks = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const r = await fetch(`${API_URL}/tasks`);
      if (!r.ok) throw new Error('Failed to fetch tasks');
      setTasks(await r.json());
    } catch (e) {
      setError('Could not load tasks. Is the backend running?');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    checkStatuses();
    fetchTasks();
    // Poll statuses every 30 seconds
    const id = setInterval(checkStatuses, 30_000);
    return () => clearInterval(id);
  }, [checkStatuses, fetchTasks]);

  // ---- add task -------------------------------------------------------------
  async function handleAdd(e) {
    e.preventDefault();
    const title = newTitle.trim();
    if (!title) return;
    setAdding(true);
    setError('');
    try {
      const r = await fetch(`${API_URL}/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title }),
      });
      if (!r.ok) {
        const data = await r.json();
        throw new Error(data.detail || 'Failed to add task');
      }
      setNewTitle('');
      await fetchTasks();
    } catch (e) {
      setError(e.message);
    } finally {
      setAdding(false);
    }
  }

  // ---- delete task ----------------------------------------------------------
  async function handleDelete(id) {
    setDeleting(id);
    setError('');
    try {
      const r = await fetch(`${API_URL}/tasks/${id}`, { method: 'DELETE' });
      if (!r.ok) throw new Error('Failed to delete task');
      setTasks(prev => prev.filter(t => t.id !== id));
    } catch (e) {
      setError(e.message);
    } finally {
      setDeleting(null);
    }
  }

  // ---- render ---------------------------------------------------------------
  return (
    <div className="app">
      {/* ── Header ── */}
      <header className="header">
        <div className="header-inner">
          <div className="header-title">
            <span className="header-icon">🚀</span>
            <h1>DevOps Task Dashboard</h1>
          </div>
          <p className="header-subtitle">
            Kubernetes · CI/CD · GitOps · AWS EKS
          </p>
        </div>
      </header>

      <main className="main">
        {/* ── Status Bar ── */}
        <section className="card status-card">
          <h2 className="section-title">System Status</h2>
          <div className="status-row">
            <StatusBadge label="Backend API" status={apiStatus} />
            <StatusBadge label="Database"    status={dbStatus}  />
          </div>
        </section>

        {/* ── Add Task ── */}
        <section className="card">
          <h2 className="section-title">Add Task</h2>
          <form className="add-form" onSubmit={handleAdd}>
            <input
              className="input"
              type="text"
              placeholder="e.g. Configure Helm chart for backend …"
              value={newTitle}
              onChange={e => setNewTitle(e.target.value)}
              maxLength={200}
              disabled={adding}
            />
            <button
              className="btn btn-add"
              type="submit"
              disabled={adding || !newTitle.trim()}
            >
              {adding ? 'Adding…' : '+ Add'}
            </button>
          </form>
          {error && <p className="error-msg">⚠ {error}</p>}
        </section>

        {/* ── Task List ── */}
        <section className="card">
          <div className="task-list-header">
            <h2 className="section-title">Tasks</h2>
            <span className="task-count">{tasks.length} task{tasks.length !== 1 ? 's' : ''}</span>
          </div>

          {loading ? (
            <p className="placeholder">Loading tasks…</p>
          ) : tasks.length === 0 ? (
            <p className="placeholder">No tasks yet. Add one above!</p>
          ) : (
            <ul className="task-list">
              {tasks.map(task => (
                <TaskItem
                  key={task.id}
                  task={task}
                  onDelete={handleDelete}
                  deleting={deleting}
                />
              ))}
            </ul>
          )}
        </section>
      </main>

      <footer className="footer">
        <p>DevOps Task Dashboard · FastAPI + React + PostgreSQL · Docker Compose</p>
      </footer>
    </div>
  );
}
