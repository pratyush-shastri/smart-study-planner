"""
Application configuration for Smart Student Study Planner & Performance Analyzer.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    """Central configuration class for Flask, SQLite, MongoDB, and file paths."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "smart-study-planner-app-secret-2026")
    DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() == "true"

    # SQLite primary working database
    DATA_DIR = os.path.join(BASE_DIR, "data")
    REPORTS_DIR = os.path.join(BASE_DIR, "reports")
    DATABASE_PATH = os.environ.get(
        "SQLITE_DB_PATH", os.path.join(DATA_DIR, "study_planner.db")
    )
    SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")
    SAMPLE_CSV_PATH = os.path.join(DATA_DIR, "sample_marks.csv")

    # MongoDB optional NoSQL database (configured via env or UI settings)
    MONGODB_URI = os.environ.get("MONGODB_URI", "")
    MONGODB_DB_NAME = os.environ.get("MONGODB_DB_NAME", "smart_study_planner")

    # Academic defaults
    WEAK_SUBJECT_THRESHOLD = 60.0
    STRONG_SUBJECT_THRESHOLD = 75.0
    DAILY_STUDY_TARGET_HOURS = 4.0
