# S3DO 3.0 Alpha 3 — Multi-Library Foundation

S3DO now treats each indexed directory as a **library** with a name, path, and profile.

Profiles included:

- `3d`
- `documents`
- `images`
- `projects`
- `downloads`
- `generic`

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## First commands

```bash
s3do init
s3do library add 3d-models ~/3D 3d
s3do library add documents ~/Documents documents
s3do library add images ~/Pictures images
s3do library add downloads ~/Downloads downloads
s3do library list
s3do profiles
s3do-ui
```

Database location:

```text
~/.local/share/s3do/s3do.db
```
