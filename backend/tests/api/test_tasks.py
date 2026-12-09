from datetime import datetime


def test_create_task_returns_server_timestamps_and_sla_deadline(client) -> None:
    response = client.post(
        "/api/tasks",
        json={
            "title": "  Investigate outage ",
            "description": "Check the production logs",
            "priority": "High",
        },
    )

    assert response.status_code == 201
    task = response.json()
    assert task["id"] > 0
    assert task["title"] == "Investigate outage"
    assert task["description"] == "Check the production logs"
    assert task["priority"] == "High"
    assert task["status"] == "pending"
    assert task["completed_at"] is None
    created_at = datetime.fromisoformat(task["created_at"].replace("Z", "+00:00"))
    due_at = datetime.fromisoformat(task["due_at"].replace("Z", "+00:00"))
    assert (due_at - created_at).total_seconds() == 4 * 60 * 60
    assert task["updated_at"] == task["created_at"]
    assert task["is_overdue"] is False


def test_list_tasks_returns_newest_first_and_get_returns_one_task(client) -> None:
    first = client.post(
        "/api/tasks",
        json={"title": "First", "priority": "Low"},
    ).json()
    second = client.post(
        "/api/tasks",
        json={"title": "Second", "priority": "Medium"},
    ).json()

    listed = client.get("/api/tasks")
    fetched = client.get(f"/api/tasks/{first['id']}")

    assert listed.status_code == 200
    assert [task["id"] for task in listed.json()["items"]] == [
        second["id"],
        first["id"],
    ]
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "First"


def test_task_endpoints_return_safe_validation_and_not_found_errors(client) -> None:
    invalid = client.post(
        "/api/tasks",
        json={"title": "  ", "priority": "Urgent"},
    )
    missing = client.get("/api/tasks/999")

    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "validation_error"
    assert invalid.json()["error"]["fields"]
    assert missing.status_code == 404
    assert missing.json() == {
        "error": {"code": "not_found", "message": "Task not found."}
    }


def test_create_task_rejects_client_managed_timestamps(client) -> None:
    response = client.post(
        "/api/tasks",
        json={
            "title": "Task",
            "priority": "High",
            "created_at": "2026-01-01T10:00:00Z",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
