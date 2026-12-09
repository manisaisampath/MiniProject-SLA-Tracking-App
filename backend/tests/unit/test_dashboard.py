from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.db.connection import connection, initialize_database
from app.services import dashboard as dashboard_service
from app.services.sla import format_timestamp


def insert_task(
    database_path: Path,
    title: str,
    priority: str,
    status: str,
    due_at: datetime,
    created_at: datetime,
    completed_at: datetime | None = None,
) -> None:
    with connection(database_path) as db:
        db.execute(
            """
            INSERT INTO tasks (
                title, priority, status, created_at, due_at, updated_at, completed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                priority,
                status,
                format_timestamp(created_at),
                format_timestamp(due_at),
                format_timestamp(completed_at or created_at),
                format_timestamp(completed_at) if completed_at else None,
            ),
        )


def test_dashboard_metrics_share_one_as_of_instant_and_match_task_states(
    database_path: Path, monkeypatch
) -> None:
    initialize_database(database_path)
    as_of = datetime(2026, 1, 5, 12, tzinfo=timezone.utc)
    created_at = as_of - timedelta(days=2)
    insert_task(
        database_path,
        "Overdue high",
        "High",
        "pending",
        as_of - timedelta(microseconds=1),
        created_at,
    )
    insert_task(
        database_path,
        "Completed medium",
        "Medium",
        "completed",
        as_of - timedelta(days=1),
        created_at,
        as_of - timedelta(hours=1),
    )
    insert_task(
        database_path,
        "Due now low",
        "Low",
        "pending",
        as_of,
        created_at,
    )
    insert_task(
        database_path,
        "Future high",
        "High",
        "pending",
        as_of + timedelta(hours=1),
        created_at,
    )
    monkeypatch.setattr(dashboard_service, "utc_now", lambda: as_of)

    summary = dashboard_service.get_dashboard_summary(database_path)

    assert summary.as_of == as_of
    assert summary.total_tasks == 4
    assert summary.pending_tasks == 3
    assert summary.completed_tasks == 1
    assert summary.overdue_tasks == 1
    assert summary.by_priority.high == 2
    assert summary.by_priority.medium == 1
    assert summary.by_priority.low == 1
