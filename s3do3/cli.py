from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sqlite3
import sys

from . import __version__
from .config import load_settings, read_categories, read_keywords
from .db import connect
from .indexer import rebuild_index, normalize_name
from .reports import dashboard, stats


def search(conn: sqlite3.Connection, terms: list[str]) -> int:
    query = " ".join(terms).strip()
    if not query:
        print("Enter a search term.", file=sys.stderr)
        return 2
    words = normalize_name(query).split()
    clauses, params = [], []
    for word in words:
        clauses.append("(normalized_name LIKE ? OR lower(category) LIKE ?)")
        params.extend((f"%{word}%", f"%{word}%"))
    sql = "SELECT name, category, path FROM models WHERE " + " AND ".join(clauses) + " ORDER BY category, name LIMIT 200"
    rows = conn.execute(sql, params).fetchall()
    if not rows:
        print(f"No models found for: {query}")
        return 1
    print(f"Search results for: {query}\n")
    current = None
    for row in rows:
        if row["category"] != current:
            current = row["category"]
            print(f"[{current}]")
        print(f"  {row['name']}\n    {row['path']}")
    print(f"\n{len(rows)} result(s)")
    return 0


def doctor(settings) -> int:
    checks = [
        ("Python", sys.version.split()[0]),
        ("Database", str(settings.database)),
        ("Categories", f"{len(read_categories(settings.categories_file))} loaded"),
        ("Keywords", f"{len(read_keywords(settings.keywords_file))} loaded"),
        ("Chafa", shutil.which("chafa") or "not installed (optional)"),
        ("xdg-open", shutil.which("xdg-open") or "not installed (optional)"),
    ]
    print("S3DO 3 system check\n" + "-" * 52)
    for label, value in checks:
        print(f"{label:<14}: {value}")
    return 0


def interactive(conn: sqlite3.Connection, settings) -> int:
    while True:
        print("\n" + dashboard(conn))
        print("\n[I] Index library  [S] Search  [R] Reports  [D] Doctor  [Q] Quit")
        choice = input("> ").strip().casefold()
        if choice == "q":
            return 0
        if choice == "i":
            value = input("Library path: ").strip()
            if value:
                try:
                    result = rebuild_index(conn, Path(value))
                    print(f"Indexed {result.models} models in {result.categories} categories.")
                except Exception as exc:
                    print(f"Index failed: {exc}", file=sys.stderr)
        elif choice == "s":
            search(conn, input("Search: ").split())
        elif choice == "r":
            print(stats(conn))
        elif choice == "d":
            doctor(settings)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="s3do", description="Swan 3D Organizer 3 foundation release")
    parser.add_argument("--version", action="version", version=f"S3DO {__version__}")
    sub = parser.add_subparsers(dest="command")
    index = sub.add_parser("index", help="rebuild the library index")
    index.add_argument("library", type=Path)
    find = sub.add_parser("search", aliases=["find"], help="search indexed models")
    find.add_argument("terms", nargs="+")
    sub.add_parser("stats", help="show category statistics")
    sub.add_parser("dashboard", help="show library dashboard")
    sub.add_parser("doctor", help="check the installation")
    return parser


def main(argv: list[str] | None = None) -> int:
    settings = load_settings()
    parser = build_parser()
    args = parser.parse_args(argv)
    conn = connect(settings.database)
    try:
        if args.command == "index":
            result = rebuild_index(conn, args.library)
            print(f"Indexed {result.models} models in {result.categories} categories from:\n{result.root}")
            return 0
        if args.command in {"search", "find"}:
            return search(conn, args.terms)
        if args.command == "stats":
            print(stats(conn)); return 0
        if args.command == "dashboard":
            print(dashboard(conn)); return 0
        if args.command == "doctor":
            return doctor(settings)
        return interactive(conn, settings)
    finally:
        conn.close()
