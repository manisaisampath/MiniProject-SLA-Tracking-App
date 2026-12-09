from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    return tmp_path / "tasks.sqlite3"


@pytest.fixture
def client(database_path: Path):
    from app.main import create_app

    with TestClient(create_app(database_path=database_path)) as test_client:
        yield test_client
