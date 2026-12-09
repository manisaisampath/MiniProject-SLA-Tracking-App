from datetime import datetime, timedelta, timezone

from app.db.connection import initialize_database
from app.schemas.task import CreateTaskRequest, Priority, UpdateTaskRequest
from app.services import tasks as task_service
from app.services.sla import calculate_due_at


def test_priority_change_recalculates_from_original_creation_time(database_path) -> None:
    initialize_database(database_path)
    created_at = datetime(2026, 1, 1, 10, tzinfo=timezone.utc)
    task = task_service.create_task(
        database_path,
        CreateTaskRequest(title="Initial", priority=Priority.HIGH),
        now=created_at,
    )
    updated_at = created_at + timedelta(hours=2)

    updated = task_service.update_task(
        database_path,
        task.id,
        UpdateTaskRequest(
            title="Updated",
            description="New context",
            priority=Priority.LOW,
        ),
        now=updated_at,
    )

    assert updated is not None
    assert updated.title == "Updated"
    assert updated.description == "New context"
    assert updated.priority is Priority.LOW
    assert updated.created_at == created_at
    assert updated.due_at == calculate_due_at(created_at, Priority.LOW)
    assert updated.updated_at == updated_at


def test_past_recalculated_deadline_is_overdue_until_completion(database_path) -> None:
    initialize_database(database_path)
    created_at = datetime(2026, 1, 1, 10, tzinfo=timezone.utc)
    task = task_service.create_task(
        database_path,
        CreateTaskRequest(title="Late task", priority=Priority.LOW),
        now=created_at,
    )
    now = created_at + timedelta(hours=73)

    updated = task_service.update_task(
        database_path,
        task.id,
        UpdateTaskRequest(priority=Priority.HIGH),
        now=now,
    )
    completed = task_service.complete_task(database_path, task.id, now=now)
    completed_again = task_service.complete_task(
        database_path,
        task.id,
        now=now + timedelta(hours=1),
    )

    assert updated is not None and updated.is_overdue is True
    assert completed is not None
    assert completed.status.value == "completed"
    assert completed.completed_at == now
    assert completed.is_overdue is False
    assert completed_again is not None
    assert completed_again.completed_at == now
    assert completed_again.updated_at == completed.updated_at
