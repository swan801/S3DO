from pathlib import Path
from s3do.core.libraries import LibraryManager

def test_add_and_list_library(tmp_path: Path):
    database = tmp_path / "s3do.db"
    library_path = tmp_path / "documents"
    library_path.mkdir()

    manager = LibraryManager(database)
    manager.add("Documents", library_path, "documents")

    libraries = manager.list()
    assert len(libraries) == 1
    assert libraries[0].profile == "documents"
