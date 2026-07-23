from __future__ import annotations

import sqlite3


def human_size(value: int) -> str:
    amount = float(value)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if amount < 1024 or unit == "TiB":
            return f"{amount:.1f} {unit}" if unit != "B" else f"{int(amount)} B"
        amount /= 1024
    return f"{amount:.1f} TiB"


def dashboard(conn: sqlite3.Connection) -> str:
    row = conn.execute("SELECT COUNT(*) AS models, COUNT(DISTINCT category) AS categories, COALESCE(SUM(size_bytes),0) AS bytes FROM models").fetchone()
    root = conn.execute("SELECT value FROM metadata WHERE key='library_root'").fetchone()
    recent = conn.execute("SELECT name, category FROM models ORDER BY modified_ns DESC LIMIT 1").fetchone()
    lines = [
        "=" * 52,
        "             Swan 3D Organizer 3",
        "=" * 52,
        f"Library       : {root['value'] if root else 'Not indexed'}",
        f"Models        : {row['models']}",
        f"Categories    : {row['categories']}",
        f"Storage       : {human_size(row['bytes'])}",
        f"Most recent   : {recent['name'] + '  [' + recent['category'] + ']' if recent else 'None'}",
        "=" * 52,
    ]
    return "\n".join(lines)


def stats(conn: sqlite3.Connection) -> str:
    rows = conn.execute("SELECT category, COUNT(*) AS count, SUM(size_bytes) AS bytes FROM models GROUP BY category ORDER BY count DESC, category").fetchall()
    if not rows:
        return "The index is empty. Run: ./s3do index /path/to/library"
    width = max(len(r['category']) for r in rows)
    lines = ["Category statistics", "-" * 52]
    for row in rows:
        lines.append(f"{row['category']:<{width}}  {row['count']:>6}  {human_size(row['bytes']):>12}")
    return "\n".join(lines)
