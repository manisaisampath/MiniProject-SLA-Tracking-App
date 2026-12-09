from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas.task import (
    CreateTaskRequest,
    Priority,
    TaskResponse,
    UpdateTaskRequest,
)


def test_create_task_trims_title_and_accepts_optional_description() -> None:
    request = CreateTaskRequest(title="  Restore access  ", priority="High")

    assert request.title == "Restore access"
    assert request.description is None
    assert request.priority is Priority.HIGH


@pytest.mark.parametrize("title", ["", " ", "\t"])
def test_create_task_rejects_empty_title(title: str) -> None:
    with pytest.raises(ValidationError):
        CreateTaskRequest(title=title, priority="Medium")


def test_create_task_rejects_unsupported_priority_and_server_fields() -> None:
    with pytest.raises(ValidationError):
        CreateTaskRequest(title="Task", priority="Urgent")

    with pytest.raises(ValidationError):
        CreateTaskRequest(
            title="Task",
            priority="High",
            created_at="2026-01-01T10:00:00Z",
        )


def test_update_task_requires_at_least_one_valid_field() -> None:
    with pytest.raises(ValidationError):
        UpdateTaskRequest()

    with pytest.raises(ValidationError):
        UpdateTaskRequest(title=" ")

    with pytest.raises(ValidationError):
        UpdateTaskRequest(priority="Urgent")


def test_update_task_allows_clearing_description() -> None:
    request = UpdateTaskRequest(description=None)

    assert request.model_fields_set == {"description"}
    assert request.description is None


def test_task_response_includes_derived_overdue_flag() -> None:
    now = datetime(2026, 1, 1, 15, tzinfo=timezone.utc)
    response = TaskResponse(
        id=1,
        title="Task",
        description=None,
        priority="High",
        status="pending",
        created_at=datetime(2026, 1, 1, 10, tzinfo=timezone.utc),
        due_at=datetime(2026, 1, 1, 14, tzinfo=timezone.utc),
        updated_at=datetime(2026, 1, 1, 10, tzinfo=timezone.utc),
        completed_at=None,
        is_overdue=True,
    )

    assert response.due_at < now
    assert response.is_overdue is True
