"""
Central configuration for SAMS (audit fix M5).

All database paths are anchored to the project folder instead of the current
working directory, so data no longer lands in different places depending on
where ``streamlit run`` was started.

Environment variables (all optional):
    SAMS_DB_PATH    Full path of the MAIN database (users, feedback, logs ...).
    SAMS_DATA_ROOT  Folder used instead of the project folder for ALL database
                    files and backups (handy for tests / deployment).
"""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_env_file(path) -> int:
    """Minimal ``.env`` reader (KEY=VALUE per line, ``#`` comments, optional quotes).
    Values already present in the real environment are NEVER overridden.
    Returns the number of variables that were set.  The file is git-ignored; never commit it."""
    path = Path(path)
    if not path.is_file():
        return 0
    count = 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value
            count += 1
    return count


load_env_file(PROJECT_ROOT / ".env")

# logical name -> path relative to the data root (same relative names the
# project has always used, so existing databases keep working).
_DB_FILES = {
    "main": "smart_agriculture.db",            # auth, feedback, activity logs, predictions
    "domain": "data/smart_agriculture.db",     # forum, alert rules
    "sensor": "database/agriculture.db",       # sensor readings, irrigation logs
}


def data_root() -> Path:
    return Path(os.environ.get("SAMS_DATA_ROOT") or PROJECT_ROOT)


def db_path(name: str = "main") -> str:
    """Absolute path of one of the project's SQLite files."""
    if name == "main" and os.environ.get("SAMS_DB_PATH"):
        return str(Path(os.environ["SAMS_DB_PATH"]).resolve())
    return str(data_root() / _DB_FILES[name])


def backup_dir() -> Path:
    return data_root() / "backups"


def env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on")
