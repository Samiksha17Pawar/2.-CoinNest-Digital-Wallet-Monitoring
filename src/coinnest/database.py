import sqlite3
from pathlib import Path

from .config import DATABASE_PATH, ROOT_DIR

SCHEMA_PATH = ROOT_DIR / "schema.sql"


def connect(db_path=None):
    """Create and return a SQLite database connection."""
    path = Path(db_path) if db_path else DATABASE_PATH

    if str(path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def initialize_database(db_path=None):
    """Create database tables using schema.sql."""
    conn = connect(db_path)

    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema)
    conn.commit()

    return conn
