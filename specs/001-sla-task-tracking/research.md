# Research

**Status**: Planning decisions resolved; no unresolved `NEEDS CLARIFICATION` items.

## Decisions

### Runtime and application layout

- **Decision**: Create a two-project full-stack web application: Python 3.11+ with
  FastAPI/Pydantic v2 for the backend and TypeScript/React with Vite for the frontend.
  Use Node.js 22.12+ as the frontend toolchain baseline.
- **Rationale**: The project has no application source or dependency manifests.
  TypeScript gives the frontend compile-time checking for the task and dashboard
  contract. Vite documents support for React/TypeScript templates and a Node.js
  22.12+ baseline.
- **Alternatives considered**: JavaScript-only React and older Node.js versions.
  TypeScript improves contract safety for this new application; the current Vite
  baseline avoids relying on older runtimes.
- **Sources**: [React Quick Start](https://react.dev/learn);
  [Vite Getting Started](https://vite.dev/guide/).

### SQLite access and persistence

- **Decision**: Use Python's standard-library `sqlite3` through a small repository
  layer with parameterized statements and explicit transaction boundaries. Use a
  file-backed database at `backend/data/tasks.sqlite3`; initialize the first schema
  idempotently at application startup. Keep SQL out of routes and services.
- **Rationale**: The specified model is a single task table and the application has
  one shared collection. The built-in SQLite driver avoids an unnecessary ORM for
  this scope while the repository boundary preserves the constitution's separation
  requirement. A file-backed database preserves tasks across restarts.
- **Alternatives considered**: An ORM and migration framework. They add value for
  broader relational models and evolving schemas, but are unnecessary for this
  initial single-table foundation. Revisit migration tooling if schema evolution
  becomes part of a later feature.
- **Sources**: [Python `sqlite3`](https://docs.python.org/3/library/sqlite3.html)
  documents on-disk databases, parameter binding, and transaction handling;
  [SQLite Datatypes](https://www.sqlite.org/datatype3.html) documents SQLite storage
  classes and date/time representations.

### SLA time and overdue semantics

- **Decision**: Capture one aware UTC `now` for each operation. Compute a deadline by
  adding exactly 4, 24, or 72 elapsed hours to the task's creation instant. Normalize
  all persisted timestamps to one fixed-width UTC ISO-8601 text representation
  (`YYYY-MM-DDTHH:MM:SS.ffffffZ`). Return RFC 3339 UTC timestamps from the API.
  Compute overdue as `status = pending AND now > due_at`; do not store overdue as an
  independent status or run a background scheduler.
- **Rationale**: UTC arithmetic avoids daylight-saving transitions changing the
  elapsed-hour SLA. SQLite supports ISO-8601 date/time values as text; a single fixed
  UTC representation is readable and sorts chronologically. Deriving overdue on reads
  keeps task flags and dashboard metrics consistent, including when a deadline passes
  without a task edit.
- **Alternatives considered**: Local-time arithmetic, which can vary across daylight
  saving transitions; integer epoch values, which are less readable in the local
  database. Business-day calculations are excluded by the specification.
- **Sources**: [Python `datetime`](https://docs.python.org/3/library/datetime.html)
  distinguishes aware instants from ambiguous naive values and documents UTC support;
  [SQLite Datatypes](https://www.sqlite.org/datatype3.html) describes ISO-8601 TEXT,
  REAL, and INTEGER date/time storage options.

### API validation and errors

- **Decision**: Define Pydantic request/response models. Return 422 for invalid request
  data, 404 for unknown task IDs, and a consistent sanitized error envelope for
  expected failures. Do not expose SQL, stack traces, or internal exception text.
- **Rationale**: Validation at the API boundary prevents invalid priorities or blank
  titles from reaching service/database logic. Stable error shapes let the React
  client show useful feedback without coupling to implementation internals.
- **Alternatives considered**: Returning raw database errors or relying only on
  frontend validation. These would expose internals or permit malformed direct API
  requests.
- **Sources**: [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/) uses
  pytest and HTTPX-backed `TestClient`;
  [FastAPI Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/)
  documents explicit HTTP errors and custom exception handling;
  [Pydantic Validators](https://pydantic.dev/docs/validation/latest/concepts/validators/)
  describes field- and model-level validation.

### Verification stack

- **Decision**: Use pytest for backend unit/API tests, Vitest with React Testing
  Library for focused frontend tests, and Playwright Test for browser end-to-end tests.
  The Playwright suite must include task creation, task list visibility, and matching
  dashboard counts.
- **Rationale**: This covers the test layers required by the constitution and feature
  specification. Playwright documents a built-in test runner, assertions, browser
  isolation, and TypeScript project setup.
- **Alternatives considered**: Manual browser testing alone or one test layer for all
  behavior. Neither gives repeatable calculation, request/response, and end-to-end
  regression coverage.
- **Sources**: [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/);
  [Playwright Test Introduction](https://playwright.dev/docs/intro).

## Resolved Planning Assumptions

- The application has one shared task collection and no account, assignment, or
  multi-user ownership model.
- Task IDs are SQLite-generated integers. The initial SQLite schema is created
  idempotently; adding a migration framework is deferred until schema evolution is
  required.
- Task listing is ordered newest-created first, with ID as a deterministic tie-breaker.
- The dashboard uses one captured UTC `as_of` timestamp for all counts in a response.
- The UI displays UTC API timestamps in the browser's local time zone.
- No performance, uptime, compliance, or observability target was specified. The
  initial design avoids adding unrequested operational systems or numerical SLOs.
