# Swan 3D Organizer 3.0 Alpha 2

Alpha 2 adds the first **journaled transaction engine**. It can plan, apply, inspect, undo, and recover safe model moves. Version 2.2 should remain your production organizer while Version 3 is tested.

## New in Alpha 2

- Move plans are recorded in SQLite before files change
- Collision and path-safety checks
- Explicit apply step
- One-command plan-and-move with confirmation
- Multi-level journal history
- Undo latest move or a selected transaction
- Recovery check for interrupted moves
- Existing index, search, reports, dashboard, and diagnostics retained

## Transaction test

```bash
chmod +x s3do test/*.sh
./test/create_transaction_test.sh
export S3DO_DATABASE="$PWD/test-alpha2.sqlite3"
./s3do index S3DO_V3_Transaction_Test
./s3do plan-move S3DO_V3_Transaction_Test/Models/Incoming/Test_Ryobi_Holder Workshop
./s3do transactions
./s3do apply 1
./s3do transactions
./s3do undo
```

After the undo, the model should again be under:

```text
S3DO_V3_Transaction_Test/Models/Incoming/Test_Ryobi_Holder
```

Remove the isolated test database when finished:

```bash
rm -f test-alpha2.sqlite3 test-alpha2.sqlite3-shm test-alpha2.sqlite3-wal
unset S3DO_DATABASE
```

## Commands

```text
./s3do index PATH
./s3do search WORDS
./s3do stats
./s3do dashboard
./s3do doctor
./s3do plan-move SOURCE CATEGORY [--name NEW_NAME]
./s3do apply TRANSACTION_ID
./s3do move SOURCE CATEGORY [--name NEW_NAME] [--yes]
./s3do undo [TRANSACTION_ID]
./s3do transactions [--limit NUMBER]
./s3do recover
```

## Safety model

S3DO refuses a transaction when:

- The source is outside the indexed library
- The source does not exist
- The destination already exists
- The destination escapes the library root
- A directory would be moved inside itself
- Undo would overwrite an occupied original location

Alpha 2 performs no automatic deletion, merge, replacement, or overwrite.
