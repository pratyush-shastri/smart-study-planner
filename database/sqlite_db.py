"""
SQLite Database Manager implementing Unit 11: SQL Database Connectivity.
Provides parameterized CRUD operations for Students, Subjects, Marks,
Assignments, StudySessions, and ActivityLogs.
"""
import os
import sqlite3
from contextlib import contextmanager
from typing import Any

from config import Config
from modules.exceptions import DatabaseOperationError


class SQLiteDatabase:
    """Thread-safe SQLite database wrapper with full CRUD operations."""

    def __init__(self, db_path: str | None = None, schema_path: str | None = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self.schema_path = schema_path or Config.SCHEMA_PATH
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.initialize_schema()

    @contextmanager
    def get_connection(self):
        """Yield an SQLite connection with foreign keys enabled and automatic commit/rollback."""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path, timeout=15.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            yield conn
            conn.commit()
        except sqlite3.Error as exc:
            if conn:
                conn.rollback()
            raise DatabaseOperationError(f"SQLite error: {exc}") from exc
        finally:
            if conn:
                conn.close()

    def initialize_schema(self) -> None:
        """Create tables from schema.sql if they do not exist."""
        try:
            with open(self.schema_path, "r", encoding="utf-8") as f:
                schema_sql = f.read()
            with self.get_connection() as conn:
                conn.executescript(schema_sql)
        except OSError as exc:
            raise DatabaseOperationError(f"Failed to read schema file: {exc}") from exc

    # -------------------- STUDENTS CRUD --------------------

    def create_student(
        self,
        roll_number: str,
        name: str,
        email: str = "",
        semester: int = 3,
        branch: str = "Computer Science & Engineering",
        daily_target_hours: float = 4.0,
        is_demo: int = 0,
    ) -> int:
        sql = """
            INSERT INTO Students (roll_number, name, email, semester, branch, daily_target_hours, is_demo)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        with self.get_connection() as conn:
            cur = conn.execute(
                sql,
                (
                    roll_number.strip(),
                    name.strip(),
                    email.strip(),
                    int(semester),
                    branch.strip(),
                    float(daily_target_hours),
                    int(is_demo),
                ),
            )
            return int(cur.lastrowid)

    def get_all_students(self) -> list[dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM Students ORDER BY is_demo DESC, student_id ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    def get_student_by_id(self, student_id: int) -> dict[str, Any] | None:
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM Students WHERE student_id = ?", (int(student_id),)
            ).fetchone()
            return dict(row) if row else None

    def get_student_by_roll(self, roll_number: str) -> dict[str, Any] | None:
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM Students WHERE roll_number = ?", (roll_number.strip(),)
            ).fetchone()
            return dict(row) if row else None

    def update_student(self, student_id: int, **fields) -> bool:
        allowed = {"name", "email", "semester", "branch", "daily_target_hours"}
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [int(student_id)]
        with self.get_connection() as conn:
            cur = conn.execute(
                f"UPDATE Students SET {set_clause} WHERE student_id = ?", values
            )
            return cur.rowcount > 0

    def delete_student(self, student_id: int) -> bool:
        with self.get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM Students WHERE student_id = ?", (int(student_id),)
            )
            return cur.rowcount > 0

    # -------------------- SUBJECTS CRUD --------------------

    def create_subject(
        self,
        student_id: int,
        subject_code: str,
        subject_name: str,
        credits: int = 4,
        weekly_target_hours: float = 5.0,
        is_demo: int = 0,
    ) -> int:
        sql = """
            INSERT INTO Subjects (student_id, subject_code, subject_name, credits, weekly_target_hours, is_demo)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        with self.get_connection() as conn:
            cur = conn.execute(
                sql,
                (
                    int(student_id),
                    subject_code.strip().upper(),
                    subject_name.strip(),
                    int(credits),
                    float(weekly_target_hours),
                    int(is_demo),
                ),
            )
            return int(cur.lastrowid)

    def get_subjects(self, student_id: int) -> list[dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM Subjects WHERE student_id = ? ORDER BY subject_name ASC",
                (int(student_id),),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_subject_by_id(self, subject_id: int) -> dict[str, Any] | None:
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM Subjects WHERE subject_id = ?", (int(subject_id),)
            ).fetchone()
            return dict(row) if row else None

    def update_subject(self, subject_id: int, **fields) -> bool:
        allowed = {"subject_code", "subject_name", "credits", "weekly_target_hours"}
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [int(subject_id)]
        with self.get_connection() as conn:
            cur = conn.execute(
                f"UPDATE Subjects SET {set_clause} WHERE subject_id = ?", values
            )
            return cur.rowcount > 0

    def delete_subject(self, subject_id: int) -> bool:
        with self.get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM Subjects WHERE subject_id = ?", (int(subject_id),)
            )
            return cur.rowcount > 0

    # -------------------- MARKS CRUD --------------------

    def create_or_update_mark(
        self,
        student_id: int,
        subject_id: int,
        internal_marks: float,
        assignment_marks: float,
        test_marks: float,
        max_marks: float,
        exam_date: str,
        is_demo: int = 0,
    ) -> int:
        with self.get_connection() as conn:
            existing = conn.execute(
                "SELECT mark_id FROM Marks WHERE student_id = ? AND subject_id = ?",
                (int(student_id), int(subject_id)),
            ).fetchone()
            if existing:
                conn.execute(
                    """
                    UPDATE Marks
                    SET internal_marks = ?, assignment_marks = ?, test_marks = ?,
                        max_marks = ?, exam_date = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE mark_id = ?
                    """,
                    (
                        float(internal_marks),
                        float(assignment_marks),
                        float(test_marks),
                        float(max_marks),
                        exam_date,
                        int(existing["mark_id"]),
                    ),
                )
                return int(existing["mark_id"])
            cur = conn.execute(
                """
                INSERT INTO Marks (student_id, subject_id, internal_marks, assignment_marks, test_marks, max_marks, exam_date, is_demo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    int(student_id),
                    int(subject_id),
                    float(internal_marks),
                    float(assignment_marks),
                    float(test_marks),
                    float(max_marks),
                    exam_date,
                    int(is_demo),
                ),
            )
            return int(cur.lastrowid)

    def get_marks(self, student_id: int) -> list[dict[str, Any]]:
        sql = """
            SELECT m.*, s.subject_name, s.subject_code, s.credits, s.weekly_target_hours
            FROM Marks m
            JOIN Subjects s ON m.subject_id = s.subject_id
            WHERE m.student_id = ?
            ORDER BY s.subject_name ASC
        """
        with self.get_connection() as conn:
            rows = conn.execute(sql, (int(student_id),)).fetchall()
            return [dict(r) for r in rows]

    def update_mark(self, mark_id: int, **fields) -> bool:
        allowed = {"internal_marks", "assignment_marks", "test_marks", "max_marks", "exam_date"}
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        set_clause = ", ".join(f"{k} = ?" for k in updates) + ", updated_at = CURRENT_TIMESTAMP"
        values = list(updates.values()) + [int(mark_id)]
        with self.get_connection() as conn:
            cur = conn.execute(
                f"UPDATE Marks SET {set_clause} WHERE mark_id = ?", values
            )
            return cur.rowcount > 0

    def delete_mark(self, mark_id: int) -> bool:
        with self.get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM Marks WHERE mark_id = ?", (int(mark_id),)
            )
            return cur.rowcount > 0

    # -------------------- ASSIGNMENTS CRUD --------------------

    def create_assignment(
        self,
        student_id: int,
        subject_id: int,
        title: str,
        due_date: str,
        priority: str = "Medium",
        status: str = "Pending",
        description: str = "",
        is_demo: int = 0,
    ) -> int:
        sql = """
            INSERT INTO Assignments (student_id, subject_id, title, description, due_date, priority, status, is_demo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        with self.get_connection() as conn:
            cur = conn.execute(
                sql,
                (
                    int(student_id),
                    int(subject_id),
                    title.strip(),
                    description.strip(),
                    due_date,
                    priority,
                    status,
                    int(is_demo),
                ),
            )
            return int(cur.lastrowid)

    def get_assignments(self, student_id: int) -> list[dict[str, Any]]:
        sql = """
            SELECT a.*, s.subject_name, s.subject_code
            FROM Assignments a
            JOIN Subjects s ON a.subject_id = s.subject_id
            WHERE a.student_id = ?
            ORDER BY a.status DESC, a.due_date ASC
        """
        with self.get_connection() as conn:
            rows = conn.execute(sql, (int(student_id),)).fetchall()
            return [dict(r) for r in rows]

    def update_assignment(self, assignment_id: int, **fields) -> bool:
        allowed = {"subject_id", "title", "description", "due_date", "priority", "status"}
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [int(assignment_id)]
        with self.get_connection() as conn:
            cur = conn.execute(
                f"UPDATE Assignments SET {set_clause} WHERE assignment_id = ?", values
            )
            return cur.rowcount > 0

    def delete_assignment(self, assignment_id: int) -> bool:
        with self.get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM Assignments WHERE assignment_id = ?", (int(assignment_id),)
            )
            return cur.rowcount > 0

    # -------------------- STUDY SESSIONS CRUD --------------------

    def create_study_session(
        self,
        student_id: int,
        subject_id: int,
        session_date: str,
        start_time: str,
        duration_hours: float,
        planned_hours: float | None = None,
        topic: str = "",
        status: str = "Planned",
        is_demo: int = 0,
    ) -> int:
        sql = """
            INSERT INTO StudySessions (student_id, subject_id, session_date, start_time, duration_hours, planned_hours, topic, status, is_demo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        ph = float(planned_hours if planned_hours is not None else duration_hours)
        with self.get_connection() as conn:
            cur = conn.execute(
                sql,
                (
                    int(student_id),
                    int(subject_id),
                    session_date,
                    start_time,
                    float(duration_hours),
                    ph,
                    topic.strip(),
                    status,
                    int(is_demo),
                ),
            )
            return int(cur.lastrowid)

    def get_study_sessions(self, student_id: int) -> list[dict[str, Any]]:
        sql = """
            SELECT ss.*, s.subject_name, s.subject_code
            FROM StudySessions ss
            JOIN Subjects s ON ss.subject_id = s.subject_id
            WHERE ss.student_id = ?
            ORDER BY ss.session_date DESC, ss.start_time ASC
        """
        with self.get_connection() as conn:
            rows = conn.execute(sql, (int(student_id),)).fetchall()
            return [dict(r) for r in rows]

    def update_study_session(self, session_id: int, **fields) -> bool:
        allowed = {
            "subject_id",
            "session_date",
            "start_time",
            "duration_hours",
            "planned_hours",
            "topic",
            "status",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [int(session_id)]
        with self.get_connection() as conn:
            cur = conn.execute(
                f"UPDATE StudySessions SET {set_clause} WHERE session_id = ?", values
            )
            return cur.rowcount > 0

    def delete_study_session(self, session_id: int) -> bool:
        with self.get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM StudySessions WHERE session_id = ?", (int(session_id),)
            )
            return cur.rowcount > 0

    # -------------------- ACTIVITY LOGS --------------------

    def log_activity(
        self, student_id: int, action_type: str, message: str, is_demo: int = 0
    ) -> int:
        with self.get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO ActivityLogs (student_id, action_type, message, is_demo) VALUES (?, ?, ?, ?)",
                (int(student_id), action_type, message, int(is_demo)),
            )
            return int(cur.lastrowid)

    def get_recent_activities(
        self, student_id: int, limit: int = 10
    ) -> list[dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM ActivityLogs WHERE student_id = ? ORDER BY log_id DESC LIMIT ?",
                (int(student_id), int(limit)),
            ).fetchall()
            return [dict(r) for r in rows]

    def delete_demo_records(self) -> dict[str, int]:
        """Remove all records flagged with is_demo = 1."""
        counts = {}
        with self.get_connection() as conn:
            for table in (
                "ActivityLogs",
                "StudySessions",
                "Assignments",
                "Marks",
                "Subjects",
                "Students",
            ):
                cur = conn.execute(f"DELETE FROM {table} WHERE is_demo = 1")
                counts[table] = cur.rowcount
        return counts
