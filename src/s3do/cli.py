import argparse
from pathlib import Path
import sys

from s3do.config import DATABASE_PATH
from s3do.core.database import initialize
from s3do.core.libraries import LibraryManager
from s3do.core.profiles import PROFILES

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="s3do", description="Swan Smart Storage Organizer")
    parser.add_argument("--database", type=Path, default=DATABASE_PATH)
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init")
    subparsers.add_parser("profiles")

    library = subparsers.add_parser("library")
    library_sub = library.add_subparsers(dest="library_command", required=True)

    add = library_sub.add_parser("add")
    add.add_argument("name")
    add.add_argument("path", type=Path)
    add.add_argument("profile", choices=sorted(PROFILES))

    library_sub.add_parser("list")
    return parser

def main() -> None:
    args = build_parser().parse_args()

    try:
        if args.command == "init":
            initialize(args.database)
            print(f"Initialized S3DO database: {args.database}")
            return

        if args.command == "profiles":
            for key, profile in sorted(PROFILES.items()):
                print(f"{key:12} {profile.label}")
            return

        manager = LibraryManager(args.database)

        if args.library_command == "add":
            library = manager.add(args.name, args.path, args.profile)
            print(f"Added library '{library.name}' [{library.profile}] -> {library.path}")
            return

        for library in manager.list():
            state = "enabled" if library.enabled else "disabled"
            print(f"{library.name:20} {library.profile:12} {state:8} {library.path}")

    except (ValueError, FileNotFoundError, NotADirectoryError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

if __name__ == "__main__":
    main()
