# Implementation Plan: SLA Task Tracking

**Branch**: `001-sla-task-tracking` | **Date**: 2026-12-09 | **Spec**: [spec.md](./spec.md)

**Input**: Standalone task management foundation with SQLite persistence, SLA deadlines,
overdue detection, and dashboard metrics.

## Summary

Build a new full-stack task management application. A FastAPI backend validates task
requests with Pydantic and separates routes, services, and SQLite repository logic.
A React/TypeScript frontend provides task create/list/update/complete flows and the SLA
dashboard. SLA deadlines are calculated as elapsed UTC hours from task creation; overdue
status and dashboard counts are derived from the same clock snapshot.

## Technical Context

**Language/Version**: Python 3.11+; TypeScript 5.x with Node.js 22.12+

**Primary Dependencies**: FastAPI, Pydantic v2, Uvicorn, React, Vite; Python standard
library `sqlite3` for persistence

**Storage**: File-backed SQLite database at `backend/data/tasks.sqlite3`; timestamps
stored as fixed-format UTC ISO-8601 text

**Testing**: pytest and FastAPI TestClient/httpx for backend unit and API tests; Vitest
and React Testing Library for frontend units; Playwright Test for browser end-to-end

**Target Platform**: Browser-based web application with a local FastAPI service;
development supported on Windows and other platforms supported by Python and Node.js

**Project Type**: Full-stack web application

**Performance Goals**: No numeric latency or throughput target is specified. Keep
task-list and dashboard queries bounded to the local task collection and avoid
per-task query loops.

**Constraints**: SQLite is the sole persistence store. One shared task collection;
accounts, assignment, multi-user isolation, and deletion are outside scope. Use UTC for
SLA arithmetic and expose timestamps as RFC 3339 date-time values. Bind local
development services to loopback and restrict browser cross-origin access to the
configured frontend origin.

**Scale/Scope**: Single-operator application with task creation, listing, updates,
completion, three priority levels, and one dashboard summary. No external service
integration or deployment target is specified.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Pre-Design Gate

- **Clean, modular, maintainable code — PASS**: New standalone source layout; separate
  route, service, repository, schema, and reusable UI responsibilities.
- **FastAPI layer separation — PASS**: HTTP routes delegate to services; repository
  owns SQLite queries and transactions.
- **Reusable React components — PASS**: Task form/list and dashboard metrics are
  separate feature components with shared presentation primitives.
- **Pydantic validation — PASS**: Request and response models define API boundaries;
  task title, description, and priority are validated before persistence.
- **Secure APIs and explicit errors — PASS**: Parameterized SQL, restrictive local
  CORS, sanitized unexpected errors, and explicit validation/not-found responses.
- **Unit, API, and end-to-end testing — PASS**: SLA functions and dashboard metrics
  receive focused unit/API coverage; Playwright covers a full user flow.
- **Clear documentation — PASS**: This plan, data model, API contract, and quickstart
  document the design and validation path.
- **Spec-first development — PASS**: Decisions trace to [spec.md](./spec.md); no
  implementation work is included in this planning phase.

### Post-Design Gate

- **PASS**: The selected structure maintains route/service/repository separation.
- **PASS**: The single task entity and derived dashboard metrics preserve the
  constitution's SLA definitions and test requirements.
- **PASS**: No authentication or user-ownership behavior is invented; scope follows
  the specification's single shared task collection.
- **PASS**: No constitutional exceptions or unjustified project layers are required.

## Project Structure

### Documentation (this feature)

```text
specs/001-sla-task-tracking/
├── plan.md
├── research.md
├── data-model.md
├── contracts/
│   └── openapi.yaml
├── quickstart.md
└── tasks.md                 # Created by /speckit-tasks, not by this command
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── api/routes/
│   │   ├── tasks.py
│   │   └── dashboard.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   ├── connection.py
│   │   └── schema.sql
│   ├── repositories/
│   │   └── tasks.py
│   ├── schemas/
│   │   └── task.py
│   ├── services/
│   │   ├── dashboard.py
│   │   ├── sla.py
│   │   └── tasks.py
│   └── main.py
└── tests/
    ├── api/
    └── unit/

frontend/
├── e2e/
├── src/
│   ├── app/
│   ├── components/
│   ├── features/
│   │   ├── dashboard/
│   │   └── tasks/
│   └── lib/
└── tests/
    └── unit/
```

**Structure Decision**: Use two top-level projects because the feature is explicitly a
React frontend plus FastAPI backend. The backend keeps transport, validation, business
rules, and SQLite access in separate modules. The frontend groups reusable components
by task/dashboard feature. The repository currently contains no application source or
dependency manifests, so these directories define the new application foundation.
