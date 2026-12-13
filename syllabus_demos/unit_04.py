"""
UNIT 4: Advanced NumPy - Vectorized Matrix Operations.
Uses 2D NumPy arrays (students x subjects) for grace marks, student totals,
averages, subject-wise max, boolean indexing (>60), and min-max normalization.
"""
from modules.numpy_analysis import analyze_marks_matrix


def run_demo(custom_input: dict | None = None) -> dict:
    grace = float((custom_input or {}).get("grace_marks", 5.0))
    matrix = [
        [44, 88, 76, 58, 64],  # Rahul Sharma
        [78, 92, 84, 71, 75],  # Ananya Verma
        [52, 65, 59, 48, 55],  # Rohan Kulkarni
        [85, 90, 88, 82, 79],  # Sneha Patel
        [39, 58, 49, 45, 51],  # Arjun Nair
    ]
    students = ["Rahul Sharma", "Ananya Verma", "Rohan Kulkarni", "Sneha Patel", "Arjun Nair"]
    subjects = ["Mathematics", "Python", "DBMS", "Physics", "Mechanics"]

    result = analyze_marks_matrix(
        marks_matrix=matrix,
        student_names=students,
        subject_names=subjects,
        grace_marks=grace,
        threshold=60.0,
    )

    return {
        "unit_number": 4,
        "title": "Advanced NumPy - Vectorized Matrix Operations",
        "concepts": [
            "2D NumPy ndarray & broadcasting (matrix + grace)",
            "Axis reductions: np.sum(..., axis=1), np.mean(..., axis=1), np.max(..., axis=0)",
            "Boolean indexing (student_averages > 60)",
            "Vectorized Min-Max Normalization",
        ],
        "explanation": (
            "Represents a class mark-sheet as a 5x5 NumPy 2D matrix (rows = students, columns = subjects). "
            "Vectorized operations add grace marks, compute totals/averages, find subject toppers, "
            "filter students scoring >60% with boolean masks, and normalize scores to [0, 1]."
        ),
        "used_in": "modules/numpy_analysis.py",
        "source_file": "modules/numpy_analysis.py",
        "line_explanations": [
            {"lines": "with_grace = np.clip(original + float(grace_marks), 0.0, 100.0)", "meaning": "Broadcasts grace marks across every cell and caps at 100."},
            {"lines": "above_mask = student_averages > float(threshold)", "meaning": "Boolean indexing creates a True/False mask for qualifying students."},
            {"lines": "normalized = np.round((with_grace - mat_min) / (mat_max - mat_min), 4)", "meaning": "Vectorized min-max scaling across the entire matrix."},
        ],
        "sample_input": {
            "grace_marks": grace,
            "matrix_shape": "5 students x 5 subjects",
            "original_matrix": matrix,
        },
        "expected_output": "Original vs grace-adjusted matrix, student averages, >60 boolean filter, and normalized matrix.",
        "actual_output": result,
        "success": True,
    }
