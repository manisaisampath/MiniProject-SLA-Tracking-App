from datetime import datetime, timedelta, timezone

from app.db.connection import connection
from app.services.sla import format_timestamp


def test_dashboard_summary_returns_zero_counts_for_empty_collection(client) -> None:
    response = client.get("/api/dashboard/summary")

    assert response.status_code == 200
    assert response.json()["total_tasks"] == 0
    assert response.json()["pending_tasks"] == 0
    assert response.json()["completed_tasks"] == 0
    assert response.json()["overdue_tasks"] == 0
    assert response.json()["by_priority"] == {"high": 0, "medium": 0, "low": 0}
    assert response.json()["as_of"].endswith("Z")


def test_dashboard_summary_counts_mixed_priorities_and_completion(client, database_path) -> None:
    created = []
    for title, priority in (
        ("Late high", "High"),
        ("Completed medium", "Medium"),
        ("Due low", "Low"),
        ("Future high", "High"),
    ):
        response = client.post(
            "/api/tasks",
            json={"title": title, "priority": priority},
        )
        assert response.status_code == 201
        created.append(response.json())

    now = datetime.now(timezone.utc)
    past = format_timestamp(now - timedelta(hours=2))
    future = format_timestamp(now + timedelta(hours=2))
    with connection(database_path) as db:
        db.execute(
            "UPDATE tasks SET due_at = ? WHERE id = ?",
            (past, created[0]["id"]),
        )
        db.execute(
            """
            UPDATE tasks
            SET status = 'completed', due_at = ?, completed_at = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                past,
                format_timestamp(now),
                format_timestamp(now),
                created[1]["id"],
            ),
        )
        db.execute(
            "UPDATE tasks SET due_at = ? WHERE id IN (?, ?)",
            (future, created[2]["id"], created[3]["id"]),
        )

    response = client.get("/api/dashboard/summary")

    assert response.status_code == 200
    assert response.json()["total_tasks"] == 4
    assert response.json()["pending_tasks"] == 3
    assert response.json()["completed_tasks"] == 1
    assert response.json()["overdue_tasks"] == 1
    assert response.json()["by_priority"] == {"high": 2, "medium": 1, "low": 1}
