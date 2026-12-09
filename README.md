# SLA Task Tracking

A standalone task management application with priority-based service deadlines,
overdue detection, and a workload dashboard. Tasks are stored in SQLite and remain
available when the backend restarts.

## Requirements

- Python 3.11+
- Node.js 22.12+ and npm
- Chromium for the Playwright end-to-end test

## Run locally

Install the backend dependencies:

```powershell
Set-Location backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

In one PowerShell window, start the API:

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

In a second window, install and start the frontend:

```powershell
Set-Location frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open the Vite URL (normally `http://127.0.0.1:5173`). FastAPI's interactive API
documentation is available at `http://127.0.0.1:8000/docs`.

The backend binds to loopback in the documented development command and permits
cross-origin requests only from `http://127.0.0.1:5173` by default. Set
`FRONTEND_ORIGIN` to a different single HTTP(S) origin when needed.

## SLA behavior

| Priority | Deadline |
|---|---:|
| High | 4 elapsed hours |
| Medium | 24 elapsed hours |
| Low | 72 elapsed hours |

Deadlines use UTC elapsed calendar time; weekends and holidays count. A pending task
becomes overdue only after its due instant. Completed tasks are never overdue. Changing
priority recalculates the deadline from the task's original creation time.

Use the **Refresh** button on the dashboard to reload the metrics and task list so
overdue status reflects the current time without editing a task.

## Persistence

The default SQLite database is `backend/data/tasks.sqlite3`. Override its location
with `SLA_DATABASE_PATH`. The database is initialized automatically on API startup.

## Verification

Run backend unit and API tests:

```powershell
Set-Location backend
python -m pytest
```

Run frontend component tests and the production TypeScript/build check:

```powershell
Set-Location frontend
npm test
npm run build
```

With the API and frontend servers running, install Chromium once and run the browser
workflow:

```powershell
Set-Location frontend
npx playwright install chromium
npm run test:e2e
```
