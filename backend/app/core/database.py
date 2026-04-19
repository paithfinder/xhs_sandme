from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.core.config import PROJECT_ROOT, get_settings


SCHEMA_PATH = PROJECT_ROOT / "database" / "sqlite_schema.sql"


def create_connection() -> sqlite3.Connection:
    settings = get_settings()
    conn = sqlite3.connect(settings.resolved_database_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def connection_scope() -> Iterator[sqlite3.Connection]:
    conn = create_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def fetch_all(conn: sqlite3.Connection, query: str, params: tuple[object, ...] = ()) -> list[dict]:
    rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def fetch_one(conn: sqlite3.Connection, query: str, params: tuple[object, ...] = ()) -> dict | None:
    row = conn.execute(query, params).fetchone()
    return dict(row) if row else None


def fetch_value(conn: sqlite3.Connection, query: str, params: tuple[object, ...] = (), default: object | None = None) -> object | None:
    row = conn.execute(query, params).fetchone()
    if not row:
        return default
    return row[0]


def table_exists(conn: sqlite3.Connection, name: str) -> bool:
    return bool(
        conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type IN ('table', 'view') AND name = ?",
            (name,),
        ).fetchone()
    )


def read_schema_sql() -> str:
    return SCHEMA_PATH.read_text(encoding="utf-8")
