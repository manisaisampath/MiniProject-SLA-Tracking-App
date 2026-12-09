---
description: "Task list for standalone SLA task tracking implementation"
---

# Tasks: SLA Task Tracking

**Input**: Design documents from `specs/001-sla-task-tracking/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/openapi.yaml

**Tests**: Tests are required by the specification: SLA unit tests, task/dashboard API
tests, frontend component tests, and at least one Playwright end-to-end test.

**Organization**: Tasks are grouped by the three prioritized user stories in spec.md.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Tasks that can run in parallel because they use separate files and have no
  dependency on unfinished work.
- **[Story]**: User-story label for story-phase tasks.
- Every task names the file path(s) to create or modify.

## Phase 1: Setup

**Purpose**: Create the new standalone application's source layout and tool manifests.

- [X] T001 Create the planned backend, frontend, and test directory skeleton and root `.gitignore` entries for virtual environments, node_modules, SQLite data, build output, and Playwright reports in `backend/`, `frontend/`, and `.gitignore`
- [X] T002 [P] Add FastAPI, Pydantic, Uvicorn, pytest, and HTTPX dependencies in `backend/requirements.txt`
- [X] T003 [P] Configure React/TypeScript, Vite, Vitest, and Playwright dependencies/scripts and generate the npm lockfile in `frontend/package.json`, `frontend/package-lock.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/vitest.config.ts`, and `frontend/playwright.config.ts`

---

## Phase 2: Foundational

**Purpose**: Provide persistence, validated schemas, app setup, and shared frontend
infrastructure required by every story.

- [X] T004 [P] Write SQLite initialization, persistence, and invalid-constraint tests in `backend/tests/unit/test_database.py`
- [X] T005 Create the task table and SQLite connection/transaction lifecycle in `backend/app/db/schema.sql` and `backend/app/db/connection.py`, using the canonical definitions in [data-model.md](../data-model.md#task) for `Task.id`, `Task.title`, `Task.description`, `Task.priority`, `Task.status`, `Task.created_at`, `Task.due_at`, `Task.updated_at`, and `Task.completed_at`
- [X] T006 [P] Write request/response validation tests for task fields in `backend/tests/unit/test_task_schemas.py`
- [X] T007 Define Pydantic request/response schemas in `backend/app/schemas/task.py`, using the canonical definitions in [data-model.md](../data-model.md#task) for `Task.id`, `Task.title`, `Task.description`, `Task.priority`, `Task.status`, `Task.created_at`, `Task.due_at`, `Task.updated_at`, `Task.completed_at`, and derived `Task.is_overdue`
- [X] T008 [P] Configure the FastAPI application factory, loopback/CORS settings, and sanitized exception handlers in `backend/app/main.py`, `backend/app/core/config.py`, and `backend/app/api/errors.py`
- [X] T009 [P] Create the React entry point and application shell in `frontend/src/main.tsx` and `frontend/src/app/App.tsx`
- [X] T010 [P] Create shared typed API transport and error handling in `frontend/src/lib/api.ts` and `frontend/src/lib/types.ts`

**Checkpoint**: The SQLite schema, API validation boundary, backend app shell, and
frontend app shell are ready for story implementation.

---

## Phase 3: User Story 1 - Track Task Deadlines (Priority: P1) 🎯 MVP

**Goal**: Create and list tasks with priority-based due dates and a consistent overdue
flag.

**Independent Test**: Create tasks at all three priorities, verify their stored
creation/due timestamps and list entries, then evaluate overdue behavior at the exact
deadline and after it. Verify a weekend-crossing deadline is not shifted.

### Tests for User Story 1

- [X] T011 [P] [US1] Test all SLA durations, UTC elapsed-time arithmetic, weekend crossing, exact deadline, and just-after-deadline behavior in `backend/tests/unit/test_sla.py`
- [X] T012 [P] [US1] Add contract/API tests for `POST /api/tasks`, `GET /api/tasks`, and `GET /api/tasks/{task_id}` using `contracts/openapi.yaml` in `backend/tests/api/test_tasks.py`
- [X] T013 [P] [US1] Test task form validation and task-list rendering in `frontend/tests/unit/TaskForm.test.tsx` and `frontend/tests/unit/TaskList.test.tsx`

### Implementation for User Story 1

- [X] T014 [P] [US1] Implement priority targets, UTC deadline calculation, and the shared overdue predicate in `backend/app/services/sla.py`, following `Task.priority`, `Task.created_at`, `Task.due_at`, and `Task.is_overdue` in [data-model.md](../data-model.md#task)
- [X] T015 [P] [US1] Implement parameterized SQLite create/list/get operations in `backend/app/repositories/tasks.py`, mapping fields to their canonical definitions in [data-model.md](../data-model.md#task): `Task.id`, `Task.title`, `Task.description`, `Task.priority`, `Task.status`, `Task.created_at`, `Task.due_at`, `Task.updated_at`, and `Task.completed_at`
- [X] T016 [US1] Implement create/list/get business operations and response-time overdue calculation in `backend/app/services/tasks.py`, using `Task.is_overdue` from [data-model.md](../data-model.md#task)
- [X] T017 [US1] Implement task create/list/get routes and register them with the FastAPI app in `backend/app/api/routes/tasks.py` and `backend/app/main.py`
- [X] T018 [P] [US1] Implement typed task API calls for create/list/get in `frontend/src/features/tasks/api.ts`
- [X] T019 [US1] Implement task create/list UI, display due dates and overdue flags, and connect the page to the app shell in `frontend/src/features/tasks/TaskForm.tsx`, `frontend/src/features/tasks/TaskList.tsx`, `frontend/src/features/tasks/TaskPage.tsx`, and `frontend/src/app/App.tsx`

**Checkpoint**: A user can create and list persisted tasks; due dates match priority
targets, and overdue flags use the specified strict-after-deadline rule.

---

## Phase 4: User Story 2 - Review SLA Dashboard (Priority: P1)

**Goal**: Show total, pending, completed, overdue, and priority-grouped counts using
the same task and overdue definitions as the task list.

**Independent Test**: Seed a test database with tasks spanning all priorities and
completion states, then verify every dashboard metric, including that overdue is a
subset of pending and completed tasks are excluded from overdue.

### Tests for User Story 2

- [X] T020 [P] [US2] Test total, pending, completed, overdue, and all priority-group counts with a single captured clock value in `backend/tests/unit/test_dashboard.py`, using [data-model.md](../data-model.md#dashboard-summary) as the canonical metric definition
- [X] T021 [P] [US2] Add contract/API tests for `GET /api/dashboard/summary` in `backend/tests/api/test_dashboard.py`, covering empty and mixed task collections
- [X] T022 [P] [US2] Test dashboard metric labels, zero states, and displayed counts in `frontend/tests/unit/DashboardSummary.test.tsx`

### Implementation for User Story 2

- [X] T023 [P] [US2] Implement SQLite dashboard aggregate queries in `backend/app/repositories/tasks.py`, mapping `DashboardSummary.total_tasks`, `DashboardSummary.pending_tasks`, `DashboardSummary.completed_tasks`, `DashboardSummary.overdue_tasks`, `DashboardSummary.by_priority.high`, `DashboardSummary.by_priority.medium`, and `DashboardSummary.by_priority.low` to [data-model.md](../data-model.md#dashboard-summary)
- [X] T024 [US2] Implement dashboard summary calculation with one UTC `as_of` instant in `backend/app/services/dashboard.py`, following `DashboardSummary.as_of` and all metric definitions in [data-model.md](../data-model.md#dashboard-summary)
- [X] T025 [US2] Implement `GET /api/dashboard/summary` and register the dashboard router in `backend/app/api/routes/dashboard.py` and `backend/app/main.py`
- [X] T026 [P] [US2] Implement the dashboard summary view and mount it alongside task management in `frontend/src/features/dashboard/DashboardSummary.tsx`, `frontend/src/features/dashboard/api.ts`, and `frontend/src/app/App.tsx`

**Checkpoint**: Dashboard totals and priority counts match persisted tasks; overdue
counts refresh from current time without requiring a task edit.

---

## Phase 5: User Story 3 - Change Priority or Complete a Task (Priority: P2)

**Goal**: Update task details and priority, recalculate deadlines from the original
creation time, and mark tasks completed without counting them overdue.

**Independent Test**: Update a task's title/description and priority, verify its new
due date is based on creation time, then complete a past-due task and verify its
completion timestamp and dashboard counts.

### Tests for User Story 3

- [X] T027 [P] [US3] Test detail updates, priority deadline recalculation, completion timestamp, and completion idempotency in `backend/tests/unit/test_task_updates.py`
- [X] T028 [P] [US3] Add contract/API tests for `PATCH /api/tasks/{task_id}` and `POST /api/tasks/{task_id}/complete` in `backend/tests/api/test_task_updates.py`
- [X] T029 [P] [US3] Test task edit and complete interactions in `frontend/tests/unit/TaskActions.test.tsx`

### Implementation for User Story 3

- [X] T030 [US3] Implement parameterized SQLite task update and completion transactions in `backend/app/repositories/tasks.py`, applying canonical definitions for `Task.title`, `Task.description`, `Task.priority`, `Task.status`, `Task.due_at`, `Task.updated_at`, and `Task.completed_at` from [data-model.md](../data-model.md#task)
- [X] T031 [US3] Implement update/complete service behavior, priority deadline recalculation, and idempotent completion in `backend/app/services/tasks.py`, following `Task.priority`, `Task.created_at`, `Task.due_at`, `Task.status`, `Task.updated_at`, and `Task.completed_at` in [data-model.md](../data-model.md#task)
- [X] T032 [US3] Implement task PATCH and completion routes with safe 404/422 responses in `backend/app/api/routes/tasks.py`
- [X] T033 [P] [US3] Add task edit and completion controls with updated list/dashboard state in `frontend/src/features/tasks/TaskForm.tsx`, `frontend/src/features/tasks/TaskList.tsx`, and `frontend/src/features/tasks/api.ts`

**Checkpoint**: Task details and priority are editable, priority changes recalculate
deadlines, and completion excludes a task from overdue status/counts.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Verify the full task-to-dashboard journey and document local operation.

- [X] T034 [P] Add a Playwright end-to-end test that creates a task, verifies its list entry and due date, and checks dashboard counts in `frontend/e2e/task-sla-dashboard.spec.ts`
- [X] T035 [P] Document prerequisites, startup, persistence location, and test commands in `README.md`
- [X] T036 Run every validation scenario in `specs/001-sla-task-tracking/quickstart.md` and fix any failures in affected backend/frontend source files

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No prerequisites. T002 and T003 can run in parallel after T001.
- **Foundational (Phase 2)**: Depends on Setup. The database, schemas, application
  shells, and shared API client block user-story work.
- **User Story 1 (Phase 3)**: Depends on the full Foundational phase; provides the task
  create/list flow and SLA service.
- **User Story 2 (Phase 4)**: Depends on Foundational and the User Story 1 app shell for
  its combined task/dashboard view. Dashboard query and metric tests use seeded records.
- **User Story 3 (Phase 5)**: Depends on User Story 1 task services, routes, and UI
  components. It may proceed independently of dashboard implementation after US1.
- **Polish (Phase 6)**: The end-to-end journey depends on US1 and US2; final quickstart
  validation depends on all three user stories.

### User Story Dependencies

- **US1 (P1)**: Starts after Phase 2; no dependency on another user story.
- **US2 (P1)**: Dashboard calculations can use the foundational Task table, but the
  combined application view follows US1's task page/app shell.
- **US3 (P2)**: Depends on US1's task repository, service, route, and task UI; it reuses
  those modules to update and complete tasks.

Story completion graph:

```text
Setup -> Foundation -> US1 -> US2 --+
                           \-> US3 --+-> Polish
```

### Within Each User Story

- Write the requested unit/API/component tests before the corresponding implementation.
- Complete the backend repository/service/route sequence before wiring the frontend
  to the real endpoint.
- Preserve the canonical constraints in `data-model.md` and contracts in
  `contracts/openapi.yaml`.
- Validate the independent test criteria at each story checkpoint before moving on.

### Parallel Opportunities

- After T001, backend setup T002 and frontend setup T003 can run in parallel.
- In Phase 2, T004/T006 tests and T008/T009/T010 infrastructure tasks use separate
  files; T005 follows T004 and T007 follows T006.
- For US1, T011/T012/T013 tests can run in parallel; after they pass, T014 and T015
  can be developed in parallel.
- For US2, T020/T021/T022 tests can run in parallel. Dashboard repository work T023
  can proceed separately from frontend component tests.
- For US3, T027/T028/T029 tests can run in parallel. T033 frontend work can proceed
  alongside backend update/completion tasks after the tests are in place.
- After US1, US2 and US3 work can proceed in parallel where files do not overlap;
  serialize edits to `backend/app/repositories/tasks.py` and `backend/app/main.py`.
- T034 Playwright coverage and T035 README work can run in parallel after their
  prerequisites are available.

## Parallel Examples

### User Story 1

```text
Task: T011 SLA calculation unit tests in backend/tests/unit/test_sla.py
Task: T012 task API contract tests in backend/tests/api/test_tasks.py
Task: T013 task form/list tests in frontend/tests/unit/
```

### User Story 2

```text
Task: T020 dashboard metric unit tests in backend/tests/unit/test_dashboard.py
Task: T021 dashboard API contract tests in backend/tests/api/test_dashboard.py
Task: T022 dashboard component tests in frontend/tests/unit/DashboardSummary.test.tsx
```

### User Story 3

```text
Task: T027 task update/completion unit tests in backend/tests/unit/test_task_updates.py
Task: T028 task update/completion API tests in backend/tests/api/test_task_updates.py
Task: T029 task action component tests in frontend/tests/unit/TaskActions.test.tsx
```

## Implementation Strategy

### MVP First (User Story 1)

1. Complete Setup and Foundational phases.
2. Complete US1 to deliver task creation/listing with priority deadlines and overdue
   status.
3. Validate US1 independently with its unit, API, and component tests.
4. Add US2 dashboard metrics, then US3 priority editing and completion.

### Incremental Delivery

1. Setup + Foundational → persistent task foundation and application shells.
2. US1 → task creation/listing and SLA deadlines.
3. US2 → dashboard counts and priority distribution.
4. US3 → task editing, priority recalculation, and completion.
5. Polish → Playwright end-to-end journey and quickstart validation.

### Parallel Team Strategy

1. Complete Setup and Foundational phases together.
2. Within each story, run the independent tests listed above in parallel.
3. After US1, backend dashboard aggregation (US2) and task update/completion backend
   work (US3) can be assigned separately; frontend integration follows its story
   dependencies.
4. Run final browser coverage and full quickstart validation after story integration.
