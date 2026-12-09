# Feature Specification: SLA Task Tracking

**Feature Branch**: `not-created`

**Created**: 2026-12-09

**Status**: Draft

**Input**: User description: "Build a standalone task management application with SLA tracking, using SQLite for task persistence."

## Clarifications

### Session 2026-12-09

- Q: Is this feature an extension of an existing task application or a standalone application? → A: It is a standalone application with task creation, listing, updates, completion, SQLite persistence, and the specified SLA tracking and dashboard.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Track Task Deadlines (Priority: P1)

As a task manager, I want each task to have a due date based on its priority so that
I can see when work is expected and identify unfinished work that has passed its
deadline.

**Why this priority**: Reliable deadlines and overdue indicators are the core value of
SLA tracking.

**Independent Test**: Create tasks at each priority and verify their due dates, then
advance the clock past a deadline and verify the unfinished task is flagged overdue.

**Acceptance Scenarios**:

1. **Given** a task is created at a known time with High priority, **When** its due date
   is calculated, **Then** the due date is exactly 4 elapsed hours after creation.
2. **Given** a task is created with Medium or Low priority, **When** its due date is
   calculated, **Then** its due date is respectively 24 or 72 elapsed hours after
   creation.
3. **Given** a task's deadline falls on a weekend, **When** its due date is calculated,
   **Then** weekend time is included and the deadline is not shifted to a weekday.
4. **Given** an unfinished task is at its due date, **When** its status is evaluated,
   **Then** it is not overdue until the current time is later than the due date.
5. **Given** an unfinished task is past its due date, **When** it is viewed, **Then** it
   displays an overdue flag.
6. **Given** a task manager creates a task with a title and priority, **When** they view
   the task list, **Then** the task appears with its creation time and calculated due
   date. When there are no tasks, the list shows an empty state.

---

### User Story 2 - Review SLA Dashboard (Priority: P1)

As a task manager, I want a dashboard showing task totals, completion, overdue work,
and priority distribution so that I can assess the workload and act on late tasks.

**Why this priority**: The dashboard makes SLA performance and workload visible without
requiring users to inspect tasks one by one.

**Independent Test**: Prepare tasks across priorities and completion states, including
an overdue task, and verify every dashboard count against the task list.

**Acceptance Scenarios**:

1. **Given** tasks exist in multiple priorities and completion states, **When** the
   dashboard is viewed, **Then** it shows total, pending, completed, and overdue task
   counts.
2. **Given** tasks exist at each supported priority, **When** the dashboard is viewed,
   **Then** it shows a task count for High, Medium, and Low priority.
3. **Given** an unfinished task passes its deadline while the application remains open,
   **When** the dashboard data is refreshed or viewed again, **Then** the overdue count
   includes that task.
4. **Given** there are no tasks, **When** the dashboard is viewed, **Then** all counts
   are zero.

---

### User Story 3 - Change Priority or Complete a Task (Priority: P2)

As a task manager, I want priority changes to update the task deadline and completed
tasks to stop appearing overdue so that task status and SLA reporting remain accurate.

**Why this priority**: Tasks change over time, and the dashboard must reflect their
current priority and completion state.

**Independent Test**: Change an existing task's priority, verify its recalculated due
date, then complete a past-due task and verify it is no longer overdue.

**Acceptance Scenarios**:

1. **Given** a task's priority changes, **When** the change is saved, **Then** its due
   date is recalculated from its original SLA start time using the new priority target.
2. **Given** a priority change produces a due date that has already passed, **When** the
   task remains unfinished, **Then** it is immediately flagged overdue.
3. **Given** a task is overdue and unfinished, **When** it is marked complete, **Then**
   its completion time is recorded and it is no longer flagged or counted as overdue.
4. **Given** a task is completed, **When** the dashboard is viewed, **Then** it is
   included in completed tasks and is not included in overdue tasks.
5. **Given** a task exists, **When** its title or optional description is updated,
   **Then** the new details are saved and shown in the task list.

### Edge Cases

- At the exact deadline, a task is not overdue; it becomes overdue only after the
  deadline passes.
- A priority change can result in a deadline already in the past; the unfinished task
  is then overdue immediately.
- Completing an overdue task removes it from overdue counts without changing its
  priority-group count.
- Pending counts include all unfinished tasks, including overdue tasks; overdue is a
  subset of pending, not a separate mutually exclusive status.
- Priority-group counts include completed and unfinished tasks.
- Invalid priorities, malformed task data, and unknown task identifiers are rejected
  with a clear error and do not change stored task data.
- Creating a task without a valid title or supported priority is rejected without
  creating a partial record.
- Task records remain available after the application is restarted.
- Calendar-hour targets represent elapsed time; weekends and holidays do not pause or
  extend a deadline.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Users MUST be able to create tasks with a non-empty title, optional
  description, and supported priority. Each new task MUST be pending, have a unique
  system-assigned identity, record its creation time, and have a due date calculated
  from that time and its priority.
- **FR-002**: The system MUST use SLA targets of 4 hours for High, 24 hours for Medium,
  and 72 hours for Low priority.
- **FR-003**: The system MUST calculate targets using elapsed calendar time. Weekends
  and holidays MUST count toward each target.
- **FR-004**: The system MUST store each task's due date, completion status, creation
  time, last-updated time, and completion time when completed.
- **FR-005**: When a task's priority changes, the system MUST recalculate its due date
  using the task's original SLA start time and its new priority target.
- **FR-006**: The system MUST flag a task as overdue only when it is unfinished and the
  current time is later than its due date. A completed task MUST never be flagged or
  counted as overdue.
- **FR-007**: The dashboard MUST display total, pending, completed, and overdue task
  counts. Pending includes all unfinished tasks, including overdue tasks.
- **FR-008**: The dashboard MUST display task counts grouped by priority. Each priority
  count MUST include both completed and unfinished tasks.
- **FR-009**: Dashboard overdue counts MUST reflect deadlines that have passed even if
  no task was edited at the time the deadline passed. Task flags and dashboard counts
  MUST use the same overdue rule.
- **FR-010**: Task and dashboard operations MUST validate input and handle invalid data
  and unknown tasks with clear, safe errors. Rejected operations MUST NOT partially
  update task data.
- **FR-011**: The implementation MUST follow the project constitution's requirements
  for FastAPI, React, Pydantic validation, modular design, security, and explicit
  error handling.
- **FR-012**: Automated verification MUST include unit tests for every SLA calculation,
  API tests for task and dashboard operations, and at least one Playwright
  end-to-end test of a task-to-dashboard workflow.
- **FR-013**: Users MUST be able to list all persisted tasks and see each task's
  details, priority, due date, completion state, and overdue flag.
- **FR-014**: Users MUST be able to update a task's title, optional description, and
  priority. A successful update MUST persist the changed details and update its
  last-updated time.
- **FR-015**: Users MUST be able to mark an unfinished task as completed. The system
  MUST record its completion time and exclude it from overdue status and counts.
- **FR-016**: The application MUST persist task records in SQLite, including task
  details, priority, creation time, due date, completion status, last-updated time,
  and completion time when completed. Saved tasks MUST remain available after an
  application restart.
- **FR-017**: The application MUST provide task creation, listing, updates, completion,
  SLA tracking, and dashboard counts as a standalone application; these capabilities
  MUST NOT depend on an already implemented task management application.

### Key Entities *(include if data involved)*

- **Task**: A uniquely identified unit of work with a required title, optional
  description, priority, creation time, due date, completion status, last-updated time,
  and completion time when completed. The task lifecycle is pending to completed.
- **SLA deadline**: The due date derived from a task's SLA start time and the target
  associated with its current priority.
- **Dashboard metrics**: Counts of all tasks, unfinished tasks, completed tasks,
  overdue unfinished tasks, and tasks grouped by priority.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For all three supported priorities, 100% of calculated deadlines match
  the target elapsed hours, including cases where the interval crosses a weekend.
- **SC-002**: An unfinished task is flagged overdue if and only if the current time is
  later than its due date; completion always excludes it from overdue status and count.
- **SC-003**: Dashboard totals and priority counts match the underlying task records;
  pending includes overdue tasks, and completed tasks are never included in overdue.
- **SC-004**: A priority change updates the due date based on the original SLA start
  time, and the updated task timestamps and status are visible after saving.
- **SC-005**: Invalid task input and unknown task identifiers produce a clear error and
  leave stored task data unchanged.
- **SC-006**: Automated unit, API, and end-to-end coverage verifies the SLA rules, task
  operations, dashboard metrics, and one complete task-to-dashboard journey.
- **SC-007**: Users can create and list tasks, update task details and priority, and
  mark tasks complete; saved task data remains available after an application restart.
- **SC-008**: All created tasks have a unique identity, required title, supported
  priority, recorded creation time, and correctly calculated due date.

## Assumptions

- The SLA clock starts at task creation. A priority change recalculates from that
  original time rather than restarting the SLA clock.
- Pending means any task not marked complete. Overdue tasks are included in pending
  counts and also reported in the overdue count.
- Priority groups show all tasks, including completed tasks.
- SLA targets are elapsed hours between timestamps. The application's existing
  date/time display convention is retained.
- The standalone app provides one shared task collection; task deletion, task
  assignment, user accounts, and multi-user task separation are outside this feature's
  scope.
- Tasks require a non-empty title and a priority at creation; description is optional.
  Due dates are system-calculated and cannot be manually overridden.
- Task identifiers are unique and assigned by the system. Tasks have pending or
  completed status; marking a task complete is the supported completion transition.
- The feature follows the existing project constitution for the required application
  technologies and quality standards.
