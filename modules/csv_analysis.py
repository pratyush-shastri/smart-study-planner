"""
NumPy 2D Arrays Using CSV Files (Unit 5).
Reads student marks from CSV using Python's csv module into a NumPy 2D array
and computes sum, mean, max, min, row-wise sum, column-wise sum, and transpose.
"""
import csv
import os
import numpy as np

from config import Config
from modules.exceptions import InvalidCSVError


def load_csv_marks_matrix(csv_path: str | None = None) -> dict:
    """Read CSV file into a 2D NumPy array and compute matrix statistics."""
    path = csv_path or Config.SAMPLE_CSV_PATH
    if not os.path.exists(path):
        raise InvalidCSVError(f"CSV file not found: {path}")

    students: list[str] = []
    subjects: list[str] = []
    rows: list[list[float]] = []

    try:
        with open(path, mode="r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if not header or len(header) < 2:
                raise InvalidCSVError("CSV header must contain Student and at least one subject column.")
            subjects = [col.strip() for col in header[1:]]

            for line_no, row in enumerate(reader, start=2):
                if not row:
                    continue
                if len(row) != len(header):
                    raise InvalidCSVError(
                        f"Row {line_no} has {len(row)} columns, expected {len(header)}."
                    )
                students.append(row[0].strip())
                try:
                    rows.append([float(val) for val in row[1:]])
                except ValueError as exc:
                    raise InvalidCSVError(
                        f"Non-numeric mark found at CSV row {line_no}: {row[1:]}"
                    ) from exc
    except OSError as exc:
        raise InvalidCSVError(f"Unable to read CSV file: {exc}") from exc

    if not rows:
        raise InvalidCSVError("CSV file contains no student mark rows.")

    matrix = np.array(rows, dtype=float)
    row_sums = np.sum(matrix, axis=1)
    col_sums = np.sum(matrix, axis=0)
    transposed = matrix.T

    return {
        "csv_path": path,
        "students": students,
        "subjects": subjects,
        "shape": list(matrix.shape),
        "matrix": matrix.tolist(),
        "total_sum": float(np.sum(matrix)),
        "overall_mean": round(float(np.mean(matrix)), 2),
        "max_mark": float(np.max(matrix)),
        "min_mark": float(np.min(matrix)),
        "row_wise_sum": {students[i]: float(row_sums[i]) for i in range(len(students))},
        "column_wise_sum": {subjects[j]: float(col_sums[j]) for j in range(len(subjects))},
        "transpose_shape": list(transposed.shape),
        "transpose_matrix": transposed.tolist(),
    }
