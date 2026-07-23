# Swan 3D Organizer 3.0 Alpha 1

This is the engineering foundation for S3DO Version 3. It is deliberately **read-only**: it indexes and reports on the library but does not move, rename, merge, or delete models yet.

## What works

- Python 3 standard-library core; no Python packages to install
- SQLite library index stored under `~/.local/share/s3do3/`
- Fast model search
- Category and storage statistics
- Dashboard
- Installation diagnostics
- Existing `categories.conf` and `keywords.conf` formats retained
- Interactive menu and command-line operation

## Quick test

```bash
chmod +x s3do test/create_test_library.sh
./test/create_test_library.sh
./s3do doctor
./s3do index S3DO_V3_Test_Library
./s3do dashboard
./s3do search ryobi
./s3do stats
```

Running `./s3do` with no command opens the interactive menu.

## Index a real library

You may give S3DO either the directory containing `Models/` or the `Models/` directory itself:

```bash
./s3do index /path/to/3D_Organized
```

The index is rebuilt safely and does not modify the model library.

## Commands

```text
./s3do                       interactive dashboard
./s3do index PATH            rebuild the index
./s3do search WORDS          search names and categories
./s3do find WORDS            alias for search
./s3do stats                 category and storage report
./s3do dashboard             library summary
./s3do doctor                installation check
./s3do --version             version number
```

## Environment overrides

```text
S3DO_DATABASE     alternate SQLite database path
S3DO_CATEGORIES   alternate categories.conf path
S3DO_KEYWORDS     alternate keywords.conf path
```

## Next engineering milestone

Alpha 2 will add the Version 3 organization transaction engine: planned moves, collision checks, journaled multi-level undo, and recovery after interruption. Version 2.2 remains the stable organizer while Version 3 is developed.
