"""
UNIT 11: SQL Database Connectivity (SQLite CRUD).
Demonstrates actual CREATE, READ, UPDATE, and DELETE SQL operations
with parameterized queries on an isolated temporary SQLite database.
"""
import os
import tempfile
from database.sqlite_db import SQLiteDatabase


def run_demo(custom_input: dict | None = None) -> dict:
    student_name = (custom_input or {}).get("name", "Unit11 Demo Student")

    # Use a temporary SQLite file so live user data is never modified during Unit 11 demo
    tmp_dir = tempfile.mkdtemp(prefix="app_unit11_")
    tmp_db_path = os.path.join(tmp_dir, "unit11_crud_demo.db")
    db = SQLiteDatabase(db_path=tmp_db_path)

    # 1. CREATE
    sid = db.create_student(
        roll_number="CS24B999",
        name=student_name,
        email="demo.unit11@engcollege.edu",
        semester=3,
        daily_target_hours=4.5,
    )
    subj_id = db.create_subject(sid, "CS302", "Python Programming", credits=4, weekly_target_hours=6.0)
    db.create_or_update_mark(sid, subj_id, 25, 17, 42, 100, "2026-12-10")
    created_student = db.get_student_by_id(sid)

    # 2. READ
    marks_after_create = db.get_marks(sid)

    # 3. UPDATE
    db.update_student(sid, name=f"{student_name} (Updated)", daily_target_hours=5.5)
    updated_student = db.get_student_by_id(sid)

    # 4. DELETE
    deleted = db.delete_student(sid)
    after_delete = db.get_student_by_id(sid)

    try:
        os.remove(tmp_db_path)
        os.rmdir(tmp_dir)
    except OSError:
        pass

    return {
        "unit_number": 11,
        "title": "SQL Database Connectivity (SQLite CRUD)",
        "concepts": [
            "sqlite3 connections & schema initialization (schema.sql)",
            "Parameterized SQL queries (? placeholders) preventing SQL injection",
            "CREATE, READ, UPDATE, DELETE (CRUD) lifecycle",
            "Context-managed commit/rollback & sqlite3.Error handling",
        ],
        "explanation": (
            "SQLiteDatabase manages Students, Subjects, Marks, Assignments, and StudySessions tables. "
            "This live demonstration creates a student & mark record, reads it back, updates fields, "
            "and deletes it cleanly using parameterized SQL."
        ),
        "used_in": "database/sqlite_db.py & database/schema.sql",
        "source_file": "database/sqlite_db.py",
        "line_explanations": [
            {"lines": "conn.execute('PRAGMA foreign_keys = ON;')", "meaning": "Enforces relational foreign key constraints and cascade deletes."},
            {"lines": "INSERT INTO Students (...) VALUES (?, ?, ?, ?, ?, ?, ?)", "meaning": "Uses parameterized placeholders to safely bind values."},
            {"lines": "conn.commit() / conn.rollback()", "meaning": "Context manager commits valid transactions and rolls back on sqlite3.Error."},
        ],
        "sample_input": {"student_name": student_name, "roll_number": "CS24B999"},
        "expected_output": "CREATE -> READ -> UPDATE -> DELETE all succeed; record is None after DELETE.",
        "actual_output": {
            "1_CREATE_student": created_student,
            "2_READ_marks_join": marks_after_create,
            "3_UPDATE_student": updated_student,
            "4_DELETE_success": deleted,
            "5_READ_after_delete": after_delete,
        },
        "success": bool(created_student and updated_student and deleted and after_delete is None),
    }
