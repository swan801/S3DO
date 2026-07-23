from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import shutil
import sqlite3


class TransactionError(RuntimeError):
    pass


@dataclass(frozen=True)
class MovePlan:
    transaction_id: int
    source: Path
    destination: Path


def _library_root(conn: sqlite3.Connection) -> Path:
    row = conn.execute("SELECT value FROM metadata WHERE key='library_root'").fetchone()
    if not row:
        raise TransactionError("No indexed library. Run: ./s3do index /path/to/library")
    root = Path(row["value"]).expanduser().resolve()
    if not root.is_dir():
        raise TransactionError(f"Indexed library is unavailable: {root}")
    return root


def _within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _validate_name(name: str) -> str:
    value = name.strip()
    if not value or value in {".", ".."}:
        raise TransactionError("Destination name cannot be empty.")
    if "/" in value or "\0" in value:
        raise TransactionError("Destination name cannot contain '/' or a null byte.")
    return value


def plan_move(
    conn: sqlite3.Connection,
    source: Path,
    category: str,
    new_name: str | None = None,
) -> MovePlan:
    root = _library_root(conn)
    source = source.expanduser().resolve()
    if not source.exists():
        raise TransactionError(f"Source does not exist: {source}")
    if not _within(source, root):
        raise TransactionError(f"Source must be inside indexed library: {root}")
    category = _validate_name(category)
    name = _validate_name(new_name if new_name is not None else source.name)
    destination_dir = (root / category).resolve()
    if not _within(destination_dir, root):
        raise TransactionError("Destination category escapes the library root.")
    destination = destination_dir / name
    if source == destination:
        raise TransactionError("Source is already at the requested destination.")
    if destination.exists():
        raise TransactionError(f"Destination already exists: {destination}")
    if source.is_dir() and _within(destination, source):
        raise TransactionError("Cannot move a directory inside itself.")

    with conn:
        cursor = conn.execute(
            """INSERT INTO transactions(operation, source_path, destination_path, status)
               VALUES('move', ?, ?, 'planned')""",
            (str(source), str(destination)),
        )
    return MovePlan(cursor.lastrowid, source, destination)


def apply_move(conn: sqlite3.Connection, transaction_id: int) -> MovePlan:
    row = conn.execute("SELECT * FROM transactions WHERE id=?", (transaction_id,)).fetchone()
    if not row:
        raise TransactionError(f"Transaction not found: {transaction_id}")
    if row["operation"] != "move" or row["status"] != "planned":
        raise TransactionError(f"Transaction {transaction_id} is not a planned move.")

    source = Path(row["source_path"])
    destination = Path(row["destination_path"])
    if not source.exists():
        raise TransactionError(f"Source no longer exists: {source}")
    if destination.exists():
        raise TransactionError(f"Destination now exists: {destination}")

    with conn:
        conn.execute(
            "UPDATE transactions SET status='running', started_at=CURRENT_TIMESTAMP, error=NULL WHERE id=?",
            (transaction_id,),
        )
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(destination))
        with conn:
            conn.execute(
                "UPDATE transactions SET status='complete', completed_at=CURRENT_TIMESTAMP WHERE id=?",
                (transaction_id,),
            )
        return MovePlan(transaction_id, source, destination)
    except Exception as exc:
        with conn:
            conn.execute(
                "UPDATE transactions SET status='failed', error=? WHERE id=?",
                (str(exc), transaction_id),
            )
        raise TransactionError(f"Move failed: {exc}") from exc


def undo_move(conn: sqlite3.Connection, transaction_id: int | None = None) -> MovePlan:
    if transaction_id is None:
        row = conn.execute(
            "SELECT * FROM transactions WHERE operation='move' AND status='complete' ORDER BY id DESC LIMIT 1"
        ).fetchone()
    else:
        row = conn.execute("SELECT * FROM transactions WHERE id=?", (transaction_id,)).fetchone()
    if not row:
        raise TransactionError("No completed move is available to undo.")
    if row["operation"] != "move" or row["status"] != "complete":
        raise TransactionError(f"Transaction {row['id']} is not a completed move.")

    source = Path(row["source_path"])
    destination = Path(row["destination_path"])
    if not destination.exists():
        raise TransactionError(f"Moved item is missing: {destination}")
    if source.exists():
        raise TransactionError(f"Original location is occupied: {source}")

    source.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(destination), str(source))
        with conn:
            conn.execute(
                "UPDATE transactions SET status='undone', undone_at=CURRENT_TIMESTAMP WHERE id=?",
                (row["id"],),
            )
        return MovePlan(row["id"], source, destination)
    except Exception as exc:
        raise TransactionError(f"Undo failed: {exc}") from exc


def recover_interrupted(conn: sqlite3.Connection) -> list[int]:
    rows = conn.execute("SELECT * FROM transactions WHERE status='running' ORDER BY id").fetchall()
    recovered: list[int] = []
    for row in rows:
        source = Path(row["source_path"])
        destination = Path(row["destination_path"])
        if destination.exists() and not source.exists():
            status, error = "complete", "Recovered after interrupted move."
        elif source.exists() and not destination.exists():
            status, error = "failed", "Recovered: move did not complete."
        else:
            status, error = "failed", "Recovery requires manual inspection; both or neither path exist."
        with conn:
            conn.execute(
                "UPDATE transactions SET status=?, error=?, completed_at=CASE WHEN ?='complete' THEN CURRENT_TIMESTAMP ELSE completed_at END WHERE id=?",
                (status, error, status, row["id"]),
            )
        recovered.append(row["id"])
    return recovered


def list_transactions(conn: sqlite3.Connection, limit: int = 20) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT * FROM transactions ORDER BY id DESC LIMIT ?", (max(1, min(limit, 200)),)
    ).fetchall()
