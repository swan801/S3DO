from dataclasses import dataclass

@dataclass(frozen=True)
class LibraryProfile:
    key: str
    label: str
    extensions: tuple[str, ...]

PROFILES = {
    "3d": LibraryProfile("3d", "3D Models", (".stl", ".3mf", ".step", ".stp", ".fcstd", ".obj")),
    "documents": LibraryProfile("documents", "Documents", (".pdf", ".docx", ".odt", ".txt", ".md", ".rtf")),
    "images": LibraryProfile("images", "Images", (".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff")),
    "projects": LibraryProfile("projects", "Project Directories", (".py", ".sh", ".js", ".ts", ".yaml", ".yml", ".toml", ".json")),
    "downloads": LibraryProfile("downloads", "Downloads", (".zip", ".tar", ".gz", ".7z", ".deb", ".appimage", ".iso")),
    "generic": LibraryProfile("generic", "Generic Files", tuple()),
}

def get_profile(key: str) -> LibraryProfile:
    try:
        return PROFILES[key]
    except KeyError as exc:
        choices = ", ".join(sorted(PROFILES))
        raise ValueError(f"Unknown profile '{key}'. Available profiles: {choices}") from exc
