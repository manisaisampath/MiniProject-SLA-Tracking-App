from datetime import datetime, timezone
from pathlib import Path

from app.repositories import tasks as task_repository
from app.schemas.task import (
    CreateTaskRequest,
    TaskResponse,
    UpdateTaskRequest,
)
from app.services.sla import (
    calculate_due_at,
    format_timestamp,
    is_overdue,
    parse_timestamp,
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _response(row: dict, now: datetime) -> TaskResponse:
    created_at = parse_timestamp(row["created_at"])
    due_at = parse_timestamp(row["due_at"])
    updated_at = parse_timestamp(row["updated_at"])
    completed_at = (
        parse_timestamp(row["completed_at"]) if row["completed_at"] else None
    )
    return TaskResponse(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        priority=row["priority"],
        status=row["status"],
        created_at=created_at,
        due_at=due_at,
        updated_at=updated_at,
        completed_at=completed_at,
        is_overdue=is_overdue(row["status"], due_at, now),
    )


def create_task(
    database: str | Path,
    payload: CreateTaskRequest,
    now: datetime | None = None,
) -> TaskResponse:
    created_at = now or utc_now()
    due_at = calculate_due_at(created_at, payload.priority)
    timestamp = format_timestamp(created_at)
    row = task_repository.create_task(
        database,
        {
            "title": payload.title,
            "description": payload.description,
            "priority": payload.priority.value,
            "status": "pending",
            "created_at": timestamp,
            "due_at": format_timestamp(due_at),
            "updated_at": timestamp,
            "completed_at": None,
        },
    )
    return _response(row, created_at)


def list_tasks(database: str | Path, now: datetime | None = None) -> list[TaskResponse]:
    as_of = now or utc_now()
    return [
        _response(row, as_of)
        for row in task_repository.list_tasks(database)
    ]


def get_task(
    database: str | Path, task_id: int, now: datetime | None = None
) -> TaskResponse | None:
    row = task_repository.get_task(database, task_id)
    if row is None:
        return None
    return _response(row, now or utc_now())


def update_task(
    database: str | Path,
    task_id: int,
    payload: UpdateTaskRequest,
    now: datetime | None = None,
) -> TaskResponse | None:
    existing = task_repository.get_task(database, task_id)
    if existing is None:
        return None

    updated_at = now or utc_now()
    changes = payload.model_dump(exclude_unset=True)
    if "priority" in changes:
        priority = changes["priority"]
        changes["priority"] = priority.value
        due_at = format_timestamp(
            calculate_due_at(
                parse_timestamp(existing["created_at"]),
                priority,
            )
        )
    else:
        due_at = None

    row = task_repository.update_task(
        database,
        task_id,
        changes,
        format_timestamp(updated_at),
        due_at,
    )
    if row is None:
        return None
    return _response(row, updated_at)


def complete_task(
    database: str | Path,
    task_id: int,
    now: datetime | None = None,
) -> TaskResponse | None:
    completed_at = now or utc_now()
    row = task_repository.complete_task(
        database,
        task_id,
        format_timestamp(completed_at),
    )
    if row is None:
        return None
    return _response(row, completed_at)
