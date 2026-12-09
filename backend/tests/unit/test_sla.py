from datetime import datetime, timedelta, timezone

import pytest

from app.schemas.task import Priority, TaskStatus
from app.services.sla import calculate_due_at, is_overdue, priority_duration


@pytest.mark.parametrize(
    ("priority", "hours"),
    [
        (Priority.HIGH, 4),
        (Priority.MEDIUM, 24),
        (Priority.LOW, 72),
    ],
)
def test_priority_targets_are_elapsed_hours(priority: Priority, hours: int) -> None:
    created_at = datetime(2026, 1, 2, 22, 30, tzinfo=timezone.utc)

    due_at = calculate_due_at(created_at, priority)

    assert due_at == created_at + timedelta(hours=hours)
    assert priority_duration(priority) == timedelta(hours=hours)


def test_weekend_time_counts_toward_deadline() -> None:
    created_at = datetime(2026, 1, 2, 23, tzinfo=timezone.utc)

    due_at = calculate_due_at(created_at, Priority.HIGH)

    assert due_at == datetime(2026, 1, 3, 3, tzinfo=timezone.utc)
    assert due_at.weekday() == 5


def test_deadline_is_not_overdue_at_exact_instant() -> None:
    due_at = datetime(2026, 1, 3, 3, tzinfo=timezone.utc)

    assert not is_overdue(TaskStatus.PENDING, due_at, due_at)
    assert is_overdue(
        TaskStatus.PENDING,
        due_at,
        due_at + timedelta(microseconds=1),
    )


def test_completed_tasks_are_never_overdue() -> None:
    due_at = datetime(2026, 1, 1, tzinfo=timezone.utc)

    assert not is_overdue(
        TaskStatus.COMPLETED,
        due_at,
        due_at + timedelta(days=1),
    )


def test_naive_timestamps_are_rejected() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        calculate_due_at(datetime(2026, 1, 1), Priority.HIGH)
