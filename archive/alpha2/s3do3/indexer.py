from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
import os
import re
import sqlite3

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}
MODEL_EXTENSIONS = {".stl", ".3mf", ".step", ".stp", ".fcstd", ".obj"}
IGNORE_NAMES = {"Trash", ".git", "__pycache__"}

@dataclass(frozen=True)
class ScanResult:
    root: Path
    models: int
    categories: int
    bytes_total: int


def normalize_name(value: str) -> str:
    text = value.casefold()
    text = re.sub(r"\b(?:remix(?:ed)?|updated|final|copy)\b", " ", text)
    text = re.sub(r"\bv(?:ersion)?\s*\d+(?:\.\d+)*\b", " ", text)
    return " ".join(re.findall(r"[a-z0-9]+", text))


def resolve_models_root(root: Path) -> Path:
    root = root.expanduser().resolve()
    candidate = root / "Models"
    return candidate if candidate.is_dir() else root


def directory_size(path: Path) -> int:
    total = 0
    try:
        for current, _, files in os.walk(path):
            for filename in files:
                try:
                    total += (Path(current) / filename).stat().st_size
                except OSError:
                    pass
    except OSError:
        pass
    return total


def find_preview(path: Path) -> str | None:
    if not path.is_dir():
        return None
    preferred = ("cover", "preview", "thumbnail", "render", "photo", "image")
    candidates: list[Path] = []
    try:
        for item in path.rglob("*"):
            if item.is_file() and item.suffix.casefold() in IMAGE_EXTENSIONS:
                candidates.append(item)
                if len(candidates) >= 100:
                    break
    except OSError:
        return None
    if not candidates:
        return None
    candidates.sort(key=lambda p: (not any(word in p.stem.casefold() for word in preferred), len(p.parts), p.name.casefold()))
    return str(candidates[0])


def iter_models(models_root: Path) -> Iterable[tuple[str, Path]]:
    try:
        categories = sorted((p for p in models_root.iterdir() if p.is_dir() and p.name not in IGNORE_NAMES), key=lambda p: p.name.casefold())
    except OSError:
        return
    for category_dir in categories:
        try:
            children = sorted(category_dir.iterdir(), key=lambda p: p.name.casefold())
        except OSError:
            continue
        for item in children:
            if item.name.startswith("."):
                continue
            if item.is_dir() or item.suffix.casefold() in MODEL_EXTENSIONS:
                yield category_dir.name, item


def rebuild_index(conn: sqlite3.Connection, library_root: Path) -> ScanResult:
    models_root = resolve_models_root(library_root)
    if not models_root.is_dir():
        raise FileNotFoundError(f"Library directory not found: {models_root}")
    records = []
    categories: set[str] = set()
    bytes_total = 0
    for category, item in iter_models(models_root):
        categories.add(category)
        try:
            stat = item.stat()
        except OSError:
            continue
        size = directory_size(item) if item.is_dir() else stat.st_size
        bytes_total += size
        records.append((
            item.name,
            normalize_name(item.stem if item.is_file() else item.name),
            category,
            str(item.resolve()),
            "directory" if item.is_dir() else "file",
            size,
            stat.st_mtime_ns,
            find_preview(item),
        ))
    with conn:
        conn.execute("DELETE FROM models")
        conn.executemany(
            """INSERT INTO models
               (name, normalized_name, category, path, item_type, size_bytes, modified_ns, preview_path)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            records,
        )
        conn.execute("INSERT OR REPLACE INTO metadata(key, value) VALUES('library_root', ?)", (str(models_root),))
        conn.execute("INSERT OR REPLACE INTO metadata(key, value) VALUES('last_index_count', ?)", (str(len(records)),))
    return ScanResult(models_root, len(records), len(categories), bytes_total)
