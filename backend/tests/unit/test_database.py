import sqlite3
from pathlib import Path

import pytest

from app.db.connection import connection, initialize_database


def insert_task(db_path: Path, **overrides: str | None) -> None:
    values = {
        "title": "Task",
        "description": None,
        "priority": "High",
        "status": "pending",
        "created_at": "2026-01-01T10:00:00.000000Z",
        "due_at": "2026-01-01T14:00:00.000000Z",
        "updated_at": "2026-01-01T10:00:00.000000Z",
        "completed_at": None,
    }
    values.update(overrides)
    with connection(db_path) as db:
        db.execute(
            """
            INSERT INTO tasks (
                title, description, priority, status, created_at, due_at,
                updated_at, completed_at
            ) VALUES (
                :title, :description, :priority, :status, :created_at, :due_at,
                :updated_at, :completed_at
            )
            """,
            values,
        )


def test_initialize_database_is_idempotent_and_creates_task_table(database_path: Path) -> None:
    initialize_database(database_path)
    initialize_database(database_path)

    with connection(database_path) as db:
        columns = {row["name"] for row in db.execute("PRAGMA table_info(tasks)")}

    assert {
        "id",
        "title",
        "description",
        "priority",
        "status",
        "created_at",
        "due_at",
        "updated_at",
        "completed_at",
    } <= columns


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "   "),
        ("priority", "Urgent"),
        ("status", "blocked"),
        ("completed_at", "2026-01-01T11:00:00.000000Z"),
    ],
)
def test_task_constraints_reject_invalid_values(
    database_path: Path, field: str, value: str
) -> None:
    initialize_database(database_path)

    with pytest.raises(sqlite3.IntegrityError):
        insert_task(database_path, **{field: value})


def test_connection_rolls_back_failed_transaction(database_path: Path) -> None:
    initialize_database(database_path)

    with pytest.raises(RuntimeError, match="abort transaction"):
        with connection(database_path) as db:
            db.execute(
                """
                INSERT INTO tasks (
                    title, priority, status, created_at, due_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    "Task",
                    "High",
                    "pending",
                    "2026-01-01T10:00:00.000000Z",
                    "2026-01-01T14:00:00.000000Z",
                    "2026-01-01T10:00:00.000000Z",
                ),
            )
            raise RuntimeError("abort transaction")

    with connection(database_path) as db:
        count = db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]

    assert count == 0
