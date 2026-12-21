"""
SQLite backup helper (used before every schema migration).

Uses SQLite's online backup API (safe while the database is open, also on
Windows), then VERIFIES the copy (integrity_check + per-table row counts)
before reporting success.  If anything fails a BackupError is raised and the
caller must NOT continue with the migration.
"""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from utils.config import backup_dir as default_backup_dir


class BackupError(RuntimeError):
    pass


def _table_counts(conn: sqlite3.Connection) -> dict:
    names = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    return {n: conn.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0] for n in names}


def backup_database(db_file, dest_dir=None, keep: int = 20) -> Optional[Path]:
    """Create a verified backup. Returns the backup path, or None if the
    database file does not exist yet (nothing to protect)."""
    src_path = Path(db_file)
    if not src_path.exists() or src_path.stat().st_size == 0:
        return None
    dest_dir = Path(dest_dir) if dest_dir else default_backup_dir()
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
        dest = dest_dir / f"{src_path.stem}_{stamp}.db"
        src = sqlite3.connect(str(src_path))
        try:
            dst = sqlite3.connect(str(dest))
            try:
                src.backup(dst)
            finally:
                dst.close()
            src_counts = _table_counts(src)
        finally:
            src.close()
        chk = sqlite3.connect(str(dest))
        try:
            ok = chk.execute("PRAGMA integrity_check").fetchone()[0]
            dst_counts = _table_counts(chk)
        finally:
            chk.close()
        if ok != "ok":
            raise BackupError(f"integrity_check failed on backup: {ok}")
        if src_counts != dst_counts:
            raise BackupError("row counts differ between database and backup")
    except BackupError:
        raise
    except Exception as exc:  # any failure => caller must abort the migration
        raise BackupError(f"could not back up {src_path}: {exc}") from exc
    _prune(dest_dir, src_path.stem, keep)
    return dest


def _prune(dest_dir: Path, stem: str, keep: int) -> None:
    files = sorted(dest_dir.glob(f"{stem}_*.db"))
    for old in files[:-keep] if keep > 0 else []:
        try:
            old.unlink()
        except OSError:
            pass
