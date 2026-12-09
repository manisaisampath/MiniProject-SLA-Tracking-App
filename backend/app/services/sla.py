from datetime import datetime, timedelta, timezone

from app.schemas.task import Priority, TaskStatus


_PRIORITY_HOURS = {
    Priority.HIGH: 4,
    Priority.MEDIUM: 24,
    Priority.LOW: 72,
}


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("SLA timestamps must be timezone-aware.")
    return value.astimezone(timezone.utc)


def priority_duration(priority: Priority | str) -> timedelta:
    try:
        normalized_priority = Priority(priority)
    except ValueError as exc:
        raise ValueError("Priority must be High, Medium, or Low.") from exc
    return timedelta(hours=_PRIORITY_HOURS[normalized_priority])


def calculate_due_at(created_at: datetime, priority: Priority | str) -> datetime:
    return _as_utc(created_at) + priority_duration(priority)


def is_overdue(
    status: TaskStatus | str, due_at: datetime, now: datetime
) -> bool:
    try:
        normalized_status = TaskStatus(status)
    except ValueError as exc:
        raise ValueError("Status must be pending or completed.") from exc
    if normalized_status is TaskStatus.COMPLETED:
        return False
    return _as_utc(now) > _as_utc(due_at)


def format_timestamp(value: datetime) -> str:
    return _as_utc(value).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def parse_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return _as_utc(parsed)
