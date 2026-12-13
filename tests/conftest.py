"""Pytest fixtures providing isolated temporary SQLite databases and Flask test clients."""
import os
import sys
import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from database.sqlite_db import SQLiteDatabase


@pytest.fixture()
def temp_db(tmp_path):
    db_file = tmp_path / "test_planner.db"
    return SQLiteDatabase(db_path=str(db_file))


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_app.db"
    reports_dir = tmp_path / "reports"
    app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(db_file),
            "REPORTS_DIR": str(reports_dir),
            "MONGODB_URI": "",
        }
    )
    with app.test_client() as test_client:
        yield test_client
