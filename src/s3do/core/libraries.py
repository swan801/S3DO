from dataclasses import dataclass
from pathlib import Path
import sqlite3

from s3do.core.database import connect, initialize
from s3do.core.profiles import get_profile

@dataclass(frozen=True)
class Library:
    id: int
    name: str
    path: Path
    profile: str
    enabled: bool

class LibraryManager:
    def __init__(self, database_path: Path):
        self.database_path = database_path
        initialize(database_path)

    def add(self, name: str, path: Path, profile: str) -> Library:
        get_profile(profile)
        resolved_path = path.expanduser().resolve()

        if not resolved_path.exists():
            raise FileNotFoundError(f"Library path does not exist: {resolved_path}")
        if not resolved_path.is_dir():
            raise NotADirectoryError(f"Library path is not a directory: {resolved_path}")

        try:
            with connect(self.database_path) as connection:
                cursor = connection.execute(
                    "INSERT INTO libraries(name, path, profile) VALUES (?, ?, ?)",
                    (name, str(resolved_path), profile),
                )
                library_id = int(cursor.lastrowid)
        except sqlite3.IntegrityError as exc:
            raise ValueError("A library with that name or path already exists.") from exc

        return Library(library_id, name, resolved_path, profile, True)

    def list(self) -> list[Library]:
        with connect(self.database_path) as connection:
            rows = connection.execute(
                "SELECT id, name, path, profile, enabled FROM libraries ORDER BY name COLLATE NOCASE"
            ).fetchall()

        return [
            Library(row["id"], row["name"], Path(row["path"]), row["profile"], bool(row["enabled"]))
            for row in rows
        ]
