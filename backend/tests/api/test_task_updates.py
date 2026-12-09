from datetime import datetime, timedelta, timezone

from app.db.connection import connection
from app.services.sla import format_timestamp


def test_patch_updates_task_and_recalculates_deadline(client) -> None:
    created = client.post(
        "/api/tasks",
        json={
            "title": "Initial title",
            "description": "Initial description",
            "priority": "Low",
        },
    ).json()

    response = client.patch(
        f"/api/tasks/{created['id']}",
        json={
            "title": "Updated title",
            "description": None,
            "priority": "High",
        },
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["title"] == "Updated title"
    assert updated["description"] is None
    assert updated["priority"] == "High"
    assert updated["created_at"] == created["created_at"]
    created_at = datetime.fromisoformat(updated["created_at"].replace("Z", "+00:00"))
    due_at = datetime.fromisoformat(updated["due_at"].replace("Z", "+00:00"))
    assert due_at == created_at + timedelta(hours=4)
    assert updated["updated_at"] >= created["updated_at"]


def test_invalid_or_unknown_update_does_not_change_task(client) -> None:
    created = client.post(
        "/api/tasks",
        json={"title": "Keep this", "priority": "Medium"},
    ).json()
    invalid = client.patch(
        f"/api/tasks/{created['id']}",
        json={"title": " "},
    )
    missing = client.patch(
        "/api/tasks/999",
        json={"title": "Unknown"},
    )
    current = client.get(f"/api/tasks/{created['id']}")

    assert invalid.status_code == 422
    assert missing.status_code == 404
    assert current.json()["title"] == "Keep this"
    assert current.json()["priority"] == "Medium"


def test_completion_is_idempotent_and_clears_overdue(client, database_path) -> None:
    created = client.post(
        "/api/tasks",
        json={"title": "Past deadline", "priority": "High"},
    ).json()
    now = datetime.now(timezone.utc)
    with connection(database_path) as db:
        db.execute(
            "UPDATE tasks SET due_at = ? WHERE id = ?",
            (format_timestamp(now - timedelta(hours=1)), created["id"]),
        )

    first = client.post(f"/api/tasks/{created['id']}/complete")
    repeated = client.post(f"/api/tasks/{created['id']}/complete")

    assert first.status_code == 200
    assert first.json()["status"] == "completed"
    assert first.json()["completed_at"] is not None
    assert first.json()["is_overdue"] is False
    assert repeated.json()["completed_at"] == first.json()["completed_at"]
    assert repeated.json()["updated_at"] == first.json()["updated_at"]


def test_completion_returns_not_found_for_unknown_task(client) -> None:
    response = client.post("/api/tasks/999/complete")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"
