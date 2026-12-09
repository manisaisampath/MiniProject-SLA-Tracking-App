<!--
Sync Impact Report
Version change: Unversioned -> 1.0.0 (initial adoption)
Modified principles: None; eight principles added for the initial constitution
Added sections: SLA Business Rules; Development Workflow
Removed sections: None
Follow-up TODOs: Confirm the original ratification date
-->
# SLA Tracking Application Constitution

## Core Principles

### I. Clean, Modular, Maintainable Code
Application code MUST have clear responsibilities, cohesive modules, and consistent
conventions. Implementations MUST favor readable, maintainable solutions over unnecessary
complexity so changes can be reviewed and safely extended.

### II. FastAPI Layer Separation
The backend MUST use FastAPI and keep HTTP routes, business services, and database access
in distinct layers. Routes handle HTTP concerns, services implement business rules, and
database logic remains behind the data-access layer.

### III. Reusable React Components
The frontend MUST use React and organize UI behavior into focused, reusable components.
Shared components MUST have consistent interfaces and MUST NOT duplicate application
business rules that belong in the backend.

### IV. Validated Inputs
Backend request data MUST be validated with Pydantic models at API boundaries. Invalid
input MUST be rejected before it reaches business or database logic.

### V. Secure APIs and Explicit Error Handling
API changes MUST follow secure development practices, including least-privilege access
and safe handling of untrusted input. Errors MUST be handled explicitly and returned
without exposing credentials, internal details, or sensitive data.

### VI. Verified Behavior
Changes MUST include appropriate unit, API, and end-to-end tests. Every SLA calculation
and dashboard metric MUST have automated tests, including deadline and overdue boundary
cases, so business behavior remains consistent across layers.

### VII. Clear Documentation
New or changed behavior MUST be documented where needed for users and maintainers.
Documentation MUST remain consistent with the implemented API, business rules, and
development workflow.

### VIII. Spec-First Development
Feature behavior and acceptance criteria MUST be captured in an approved specification
before implementation begins. Plans, tasks, implementation, and tests MUST remain
traceable to that specification; changes in scope MUST update the specification first.

## SLA Business Rules

SLA targets MUST be measured in elapsed calendar time:

- High priority: 4 hours.
- Medium priority: 24 hours.
- Low priority: 72 hours.

Weekends and holidays MUST count toward elapsed SLA time. A task's deadline MUST be
calculated from its recorded SLA start timestamp plus the target for its priority.
A task is overdue only after its deadline has passed. Task overdue status and dashboard
metrics MUST use the same deadline and comparison rule.

## Development Workflow

Specifications MUST define behavior and acceptance criteria before implementation.
Implementation plans and tasks MUST identify the affected backend, frontend, data, and
test responsibilities. Reviews MUST verify that changes follow this constitution and
that tests cover the specified behavior, including all SLA calculations and dashboard
metrics.

## Governance

Amendments MUST be reviewed and approved by the project maintainers. Each amendment
MUST update this document, record its rationale in the Sync Impact Report, and identify
any affected specifications or implementation guidance. Backward-incompatible changes
to principles or rules require a MAJOR version increment; new or materially expanded
principles or sections require a MINOR increment; clarifications and non-semantic
editorial changes require a PATCH increment.

Contributors and reviewers MUST assess proposed work for compliance with this
constitution. Non-compliant work MUST be revised or explicitly approved as an
exception by maintainers, with the rationale documented in its specification or review.
The constitution takes precedence over conflicting project guidance.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): Confirm original adoption date | **Last Amended**: 2026-12-09
