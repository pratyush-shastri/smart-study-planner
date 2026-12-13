"""Tests for SQLite CRUD operations, demo data lifecycle, and Flask API endpoints."""
from modules.demo_data import load_demo_data, reset_demo_data


def test_sqlite_crud_lifecycle(temp_db):
    sid = temp_db.create_student("CS24B500", "Ananya Verma", "ananya@eng.edu", 3)
    assert sid > 0
    student = temp_db.get_student_by_id(sid)
    assert student["name"] == "Ananya Verma"

    assert temp_db.update_student(sid, name="Ananya V.", daily_target_hours=5.0)
    assert temp_db.get_student_by_id(sid)["name"] == "Ananya V."

    subj_id = temp_db.create_subject(sid, "CS301", "Algorithms", 4, 6.0)
    mid = temp_db.create_or_update_mark(sid, subj_id, 24, 16, 40, 100, "2026-12-10")
    assert mid > 0
    assert len(temp_db.get_marks(sid)) == 1

    aid = temp_db.create_assignment(sid, subj_id, "Graph Lab", "2026-12-20", "High", "Pending")
    assert temp_db.update_assignment(aid, status="Completed")
    assert temp_db.get_assignments(sid)[0]["status"] == "Completed"

    sess_id = temp_db.create_study_session(sid, subj_id, "2026-12-13", "18:00", 2.0)
    assert temp_db.update_study_session(sess_id, status="Completed")
    assert temp_db.get_study_sessions(sid)[0]["status"] == "Completed"

    assert temp_db.delete_student(sid)
    assert temp_db.get_student_by_id(sid) is None


def test_demo_load_and_reset(temp_db):
    sid = load_demo_data(temp_db)
    assert temp_db.get_student_by_id(sid)["name"] == "Rahul Sharma"
    assert len(temp_db.get_subjects(sid)) == 5
    deleted = reset_demo_data(temp_db)
    assert deleted["Students"] >= 1
    assert temp_db.get_all_students() == []


def test_flask_api_end_to_end(client):
    # Load demo data
    r = client.post("/api/demo/load")
    assert r.status_code == 200

    # Dashboard & page routes
    for path in ["/", "/planner", "/assignments", "/performance", "/tracker", "/recommendations", "/reports", "/concepts", "/presentation"]:
        page_resp = client.get(path)
        assert page_resp.status_code == 200

    dash = client.get("/api/dashboard").get_json()
    assert dash["kpis"]["total_subjects"] == 5

    # Export CSV & PDF
    csv_resp = client.get("/api/reports/export/csv")
    assert csv_resp.status_code == 200
    assert b"Rahul Sharma" in csv_resp.data

    pdf_resp = client.get("/api/reports/export/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.data.startswith(b"%PDF")

    # Run all 12 APP syllabus unit demos via API (Units 1-11 succeed, Unit 12 honestly reports disconnected if no Mongo)
    for unit_num in range(1, 13):
        u_resp = client.post(f"/api/concepts/run/{unit_num}", json={})
        assert u_resp.status_code == 200
        u_data = u_resp.get_json()
        assert u_data["unit_number"] == unit_num
        assert len(u_data["source_code"]) > 50
        if unit_num <= 11:
            assert u_data["success"] is True

    # Invalid marks via API should return 400
    bad_marks = client.post(
        "/api/marks",
        json={"subject_name": "Math", "internal_marks": -10, "assignment_marks": 10, "test_marks": 20, "max_marks": 100},
    )
    assert bad_marks.status_code == 400
