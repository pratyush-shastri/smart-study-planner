"""
Advanced NumPy Vectorized Matrix Operations (Unit 4).
Represents student marks as a 2D NumPy array (rows = students, columns = subjects)
and performs grace marks addition, totals, averages, subject maxima,
boolean indexing (>60), and min-max normalization.
"""
import numpy as np


def analyze_marks_matrix(
    marks_matrix: list[list[float]] | np.ndarray,
    student_names: list[str] | None = None,
    subject_names: list[str] | None = None,
    grace_marks: float = 5.0,
    threshold: float = 60.0,
) -> dict:
    """Perform vectorized 2D NumPy matrix operations on student marks."""
    original = np.array(marks_matrix, dtype=float)
    if original.ndim != 2 or original.size == 0:
        raise ValueError("Marks matrix must be a non-empty 2D array.")

    n_students, n_subjects = original.shape
    students = student_names or [f"Student {i + 1}" for i in range(n_students)]
    subjects = subject_names or [f"Subject {j + 1}" for j in range(n_subjects)]

    # 1. Add grace marks (capped at 100) using vectorized NumPy operations
    with_grace = np.clip(original + float(grace_marks), 0.0, 100.0)

    # 2. Row-wise total & average for each student (axis=1)
    student_totals = np.sum(with_grace, axis=1)
    student_averages = np.round(np.mean(with_grace, axis=1), 2)

    # 3. Highest marks in each subject (axis=0)
    subject_highest = np.max(with_grace, axis=0)

    # 4. Boolean indexing: identify students with average marks above threshold (default 60)
    above_mask = student_averages > float(threshold)
    qualifying_students = [
        {"student": students[i], "average": float(student_averages[i])}
        for i in np.where(above_mask)[0]
    ]

    # 5. Min-Max normalization across the matrix: (X - min) / (max - min)
    mat_min = float(np.min(with_grace))
    mat_max = float(np.max(with_grace))
    if mat_max > mat_min:
        normalized = np.round((with_grace - mat_min) / (mat_max - mat_min), 4)
    else:
        normalized = np.zeros_like(with_grace)

    return {
        "student_names": students,
        "subject_names": subjects,
        "grace_marks": float(grace_marks),
        "threshold": float(threshold),
        "original_matrix": original.tolist(),
        "grace_applied_matrix": with_grace.tolist(),
        "student_totals": np.round(student_totals, 2).tolist(),
        "student_averages": student_averages.tolist(),
        "subject_highest": {
            subjects[j]: float(subject_highest[j]) for j in range(n_subjects)
        },
        "above_threshold_mask": above_mask.tolist(),
        "students_above_threshold": qualifying_students,
        "min_max_normalized_matrix": normalized.tolist(),
    }
