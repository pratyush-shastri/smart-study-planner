"""
UNIT 5: NumPy 2D Arrays Using CSV Files.
Reads data/sample_marks.csv using Python's csv module into a 2D NumPy array
and computes sum, mean, max, min, row-wise sum, column-wise sum, and transpose.
"""
from modules.csv_analysis import load_csv_marks_matrix


def run_demo(custom_input: dict | None = None) -> dict:
    csv_path = (custom_input or {}).get("csv_path")
    result = load_csv_marks_matrix(csv_path)

    return {
        "unit_number": 5,
        "title": "NumPy 2D Arrays Using CSV Files",
        "concepts": [
            "csv.reader file parsing with validation",
            "2D NumPy matrix construction from CSV rows",
            "Global stats (sum, mean, max, min)",
            "Row-wise sum (axis=1), Column-wise sum (axis=0), and Matrix Transpose (.T)",
        ],
        "explanation": (
            "Reads student marks from data/sample_marks.csv with Python's csv module, "
            "loads numeric scores into a NumPy 2D array, and computes row/column sums and matrix transpose."
        ),
        "used_in": "modules/csv_analysis.py & data/sample_marks.csv",
        "source_file": "modules/csv_analysis.py",
        "line_explanations": [
            {"lines": "reader = csv.reader(f); header = next(reader, None)", "meaning": "Parses header and numeric mark rows from CSV safely."},
            {"lines": "matrix = np.array(rows, dtype=float)", "meaning": "Converts nested Python lists into a contiguous 2D NumPy array."},
            {"lines": "row_sums = np.sum(matrix, axis=1); col_sums = np.sum(matrix, axis=0); transposed = matrix.T", "meaning": "Computes per-student totals, per-subject totals, and matrix transpose."},
        ],
        "sample_input": {"csv_file": "data/sample_marks.csv"},
        "expected_output": "5x5 matrix stats (sum, mean, min, max), row/column sums, and transposed matrix.",
        "actual_output": result,
        "success": True,
    }
