from pathlib import Path
from typing import Any

from app.db.connection import connection


def create_task(database: str | Path, task: dict[str, Any]) -> dict[str, Any]:
    with connection(database) as db:
        cursor = db.execute(
            """
            INSERT INTO tasks (
                title, description, priority, status, created_at, due_at,
                updated_at, completed_at
            ) VALUES (
                :title, :description, :priority, :status, :created_at, :due_at,
                :updated_at, :completed_at
            )
            """,
            task,
        )
        task_id = cursor.lastrowid
        row = db.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
    if row is None:
        raise RuntimeError("The created task could not be retrieved.")
    return dict(row)


def list_tasks(database: str | Path) -> list[dict[str, Any]]:
    with connection(database) as db:
        rows = db.execute(
            "SELECT * FROM tasks ORDER BY created_at DESC, id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def get_task(database: str | Path, task_id: int) -> dict[str, Any] | None:
    with connection(database) as db:
        row = db.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
    return dict(row) if row is not None else None


def dashboard_counts(database: str | Path, as_of: str) -> dict[str, Any]:
    with connection(database) as db:
        row = db.execute(
            """
            SELECT
                COUNT(*) AS total_tasks,
                COALESCE(SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END), 0)
                    AS pending_tasks,
                COALESCE(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END), 0)
                    AS completed_tasks,
                COALESCE(SUM(
                    CASE WHEN status = 'pending' AND due_at < ? THEN 1 ELSE 0 END
                ), 0) AS overdue_tasks,
                COALESCE(SUM(CASE WHEN priority = 'High' THEN 1 ELSE 0 END), 0)
                    AS high_count,
                COALESCE(SUM(CASE WHEN priority = 'Medium' THEN 1 ELSE 0 END), 0)
                    AS medium_count,
                COALESCE(SUM(CASE WHEN priority = 'Low' THEN 1 ELSE 0 END), 0)
                    AS low_count
            FROM tasks
            """,
            (as_of,),
        ).fetchone()
    return {
        "total_tasks": row["total_tasks"],
        "pending_tasks": row["pending_tasks"],
        "completed_tasks": row["completed_tasks"],
        "overdue_tasks": row["overdue_tasks"],
        "by_priority": {
            "high": row["high_count"],
            "medium": row["medium_count"],
            "low": row["low_count"],
        },
    }


def update_task(
    database: str | Path,
    task_id: int,
    changes: dict[str, Any],
    updated_at: str,
    due_at: str | None = None,
) -> dict[str, Any] | None:
    allowed_columns = {
        "title": "title",
        "description": "description",
        "priority": "priority",
    }
    updates = {
        column: changes[field]
        for field, column in allowed_columns.items()
        if field in changes
    }
    if "priority" in changes:
        if due_at is None:
            raise ValueError("A recalculated deadline is required for priority changes.")
        updates["due_at"] = due_at
    updates["updated_at"] = updated_at

    with connection(database) as db:
        exists = db.execute(
            "SELECT 1 FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
        if exists is None:
            return None
        assignments = ", ".join(f"{column} = ?" for column in updates)
        db.execute(
            f"UPDATE tasks SET {assignments} WHERE id = ?",
            (*updates.values(), task_id),
        )
        row = db.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
    if row is None:
        raise RuntimeError("The updated task could not be retrieved.")
    return dict(row)


def complete_task(
    database: str | Path, task_id: int, completed_at: str
) -> dict[str, Any] | None:
    with connection(database) as db:
        row = db.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
        if row is None:
            return None
        if row["status"] == "pending":
            db.execute(
                """
                UPDATE tasks
                SET status = 'completed', completed_at = ?, updated_at = ?
                WHERE id = ? AND status = 'pending'
                """,
                (completed_at, completed_at, task_id),
            )
        updated_row = db.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
    if updated_row is None:
        raise RuntimeError("The completed task could not be retrieved.")
    return dict(updated_row)
