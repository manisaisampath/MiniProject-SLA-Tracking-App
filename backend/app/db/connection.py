import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


PROJECT_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def database_path(path: str | Path | None = None) -> Path:
    if path is not None:
        return Path(path)
    configured_path = os.environ.get("SLA_DATABASE_PATH")
    if configured_path:
        return Path(configured_path)
    return PROJECT_ROOT / "backend" / "data" / "tasks.sqlite3"


@contextmanager
def connection(path: str | Path | None = None) -> Iterator[sqlite3.Connection]:
    resolved_path = database_path(path)
    resolved_path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(resolved_path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA busy_timeout = 10000")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def initialize_database(path: str | Path | None = None) -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with connection(path) as db:
        db.executescript(schema)
