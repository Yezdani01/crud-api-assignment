import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().with_name("tasks.db")
SEED_TASKS = (
    ("Read the API assignment", 1),
    ("Practice curl commands", 0),
    ("Try Swagger UI", 0),
)


@contextmanager
def connect():
    path = Path(os.environ.get("TASKS_DB_PATH", DEFAULT_DB_PATH)).expanduser()
    with closing(sqlite3.connect(path, timeout=10)) as db:
        db.row_factory = sqlite3.Row
        with db:
            yield db


def initialize():
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done BOOLEAN NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
            )
        """)
        if db.execute("PRAGMA user_version").fetchone()[0] == 0:
            if db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0:
                db.executemany("INSERT INTO tasks (title, done) VALUES (?, ?)", SEED_TASKS)
            db.execute("PRAGMA user_version = 1")
