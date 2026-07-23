from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

APP_DIR = Path(__file__).resolve().parent.parent

@dataclass(frozen=True)
class Settings:
    database: Path
    categories_file: Path
    keywords_file: Path


def load_settings() -> Settings:
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    database = Path(os.environ.get("S3DO_DATABASE", data_home / "s3do3" / "index.sqlite3"))
    return Settings(
        database=database.expanduser(),
        categories_file=Path(os.environ.get("S3DO_CATEGORIES", APP_DIR / "config" / "categories.conf")),
        keywords_file=Path(os.environ.get("S3DO_KEYWORDS", APP_DIR / "config" / "keywords.conf")),
    )


def read_categories(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def read_keywords(path: Path) -> dict[str, str]:
    rules: dict[str, str] = {}
    if not path.exists():
        return rules
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, category = line.split("=", 1)
        key, category = key.strip().casefold(), category.strip()
        if key and category:
            rules[key] = category
    return rules
