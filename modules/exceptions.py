"""
Custom exception hierarchy for academic validation and database error handling.
Demonstrates Unit 2: Exception Handling.
"""


class StudyPlannerError(Exception):
    """Base exception for all Smart Study Planner errors."""


class InvalidMarksError(StudyPlannerError):
    """Raised when marks are negative, non-numeric, or exceed maximum marks."""


class NegativeStudyHoursError(StudyPlannerError):
    """Raised when study duration or target hours are <= 0 or unrealistic."""


class MissingStudentDetailsError(StudyPlannerError):
    """Raised when required student details (name, roll number) are missing."""


class InvalidDateError(StudyPlannerError):
    """Raised when a date string does not follow YYYY-MM-DD format."""


class DatabaseOperationError(StudyPlannerError):
    """Raised when an SQLite or NoSQL database operation fails."""


class InvalidCSVError(StudyPlannerError):
    """Raised when a CSV file is missing, malformed, or contains non-numeric marks."""
