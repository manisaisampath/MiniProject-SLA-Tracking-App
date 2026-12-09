from datetime import datetime, timezone
from pathlib import Path

from app.repositories import tasks as task_repository
from app.schemas.task import DashboardSummary
from app.services.sla import format_timestamp


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def get_dashboard_summary(
    database: str | Path, now: datetime | None = None
) -> DashboardSummary:
    as_of = now or utc_now()
    counts = task_repository.dashboard_counts(database, format_timestamp(as_of))
    return DashboardSummary(as_of=as_of, **counts)
