"""
Registry and runner for all 12 Advanced Python Programming (APP) syllabus units.
Reads real source files from disk for display in Code Lab and executes real Python demos.
"""
import os
from config import BASE_DIR
from syllabus_demos import (
    unit_01,
    unit_02,
    unit_03,
    unit_04,
    unit_05,
    unit_06,
    unit_07,
    unit_08,
    unit_09,
    unit_10,
    unit_11,
    unit_12,
)

UNIT_MODULES = {
    1: unit_01,
    2: unit_02,
    3: unit_03,
    4: unit_04,
    5: unit_05,
    6: unit_06,
    7: unit_07,
    8: unit_08,
    9: unit_09,
    10: unit_10,
    11: unit_11,
    12: unit_12,
}


def read_project_source(rel_path: str) -> str:
    """Safely read actual Python source file from the project directory."""
    full_path = os.path.normpath(os.path.join(BASE_DIR, rel_path))
    if not full_path.startswith(os.path.normpath(BASE_DIR)):
        return "# Invalid source path"
    try:
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError as exc:
        return f"# Unable to read {rel_path}: {exc}"


def get_unit_metadata_list() -> list[dict]:
    """Return metadata and actual source code for all 12 units (without executing heavy demos yet)."""
    items = []
    for unit_num in range(1, 13):
        mod = UNIT_MODULES[unit_num]
        # Execute lightweight metadata extraction or run_demo safely
        data = mod.run_demo()
        data["source_code"] = read_project_source(data["source_file"])
        items.append(data)
    return items


def execute_unit_demo(
    unit_number: int, custom_input: dict | None = None, mongo_service=None
) -> dict:
    """Execute a specific syllabus unit's live Python demo and attach real source code."""
    if unit_number not in UNIT_MODULES:
        raise ValueError(f"Invalid APP syllabus unit: {unit_number}")
    mod = UNIT_MODULES[unit_number]
    if unit_number == 12:
        result = mod.run_demo(custom_input=custom_input, mongo_service=mongo_service)
    else:
        result = mod.run_demo(custom_input=custom_input)
    result["source_code"] = read_project_source(result["source_file"])
    return result
