import sqlite3
from pathlib import Path

CURRENT_SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE IF NOT EXISTS schema_info (
    version INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS libraries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    path TEXT NOT NULL UNIQUE,
    profile TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

def connect(database_path: Path) -> sqlite3.Connection:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection

def initialize(database_path: Path) -> None:
    with connect(database_path) as connection:
        connection.executescript(SCHEMA)
        row = connection.execute("SELECT version FROM schema_info LIMIT 1").fetchone()
        if row is None:
            connection.execute(
                "INSERT INTO schema_info(version) VALUES (?)",
                (CURRENT_SCHEMA_VERSION,),
            )
        elif row["version"] < CURRENT_SCHEMA_VERSION:
            migrate(connection, row["version"], CURRENT_SCHEMA_VERSION)

def migrate(connection: sqlite3.Connection, from_version: int, to_version: int) -> None:
    connection.execute("UPDATE schema_info SET version = ?", (to_version,))
