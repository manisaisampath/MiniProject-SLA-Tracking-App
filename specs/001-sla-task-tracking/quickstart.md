# Quickstart: SLA Task Tracking

This guide describes the local validation flow for the implementation created from
this plan. It does not imply that application code or dependency manifests already
exist.

## Prerequisites

- Python 3.11 or newer
- Node.js 22.12 or newer and npm
- Playwright's supported browser runtime
- Windows PowerShell, or equivalent commands for another supported platform

## Install and test the backend

From the repository root:

```powershell
Set-Location backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
```

Expected result: unit and API tests pass, including all three SLA targets, weekends,
the exact-due-time boundary, priority changes, completion exclusion, task validation,
persistence, and dashboard counts.

## Run the application

Start the backend in one PowerShell window:

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Start the frontend in another window:

```powershell
Set-Location frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open the Vite local URL printed by the frontend process. The API's interactive schema
is available at `http://127.0.0.1:8000/docs`.

## Validate the browser workflow

With the backend and frontend running, install Chromium once and run the Playwright
suite from a third window:

```powershell
Set-Location frontend
npx playwright install chromium
npm run test:e2e
```

Expected result: the browser test creates a task, verifies its priority-based due date
and list entry, and confirms the dashboard counts. The test suite also verifies a
completed task is not reported overdue.

## Persistence check

1. Create a task and confirm it appears in the list and dashboard.
2. Stop and restart the backend without deleting `backend/data/tasks.sqlite3`.
3. Confirm the task and its timestamps remain available.

## SLA boundary checks

Use the backend unit tests with a controlled UTC clock to verify:

- High, Medium, and Low deadlines are creation time plus 4, 24, and 72 elapsed hours.
- A deadline crossing a weekend is not shifted.
- A pending task is not overdue exactly at `due_at` and is overdue after `due_at`.
- A priority change recalculates from the original creation time.
- Completing an overdue task clears its overdue flag/count while retaining its priority
  group count.
