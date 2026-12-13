"""
Flask Web Application for Smart Student Study Planner and Performance Analyzer.
Connects HTML5/CSS3/JS frontend with SQLite, PyMongo, NumPy, Pandas,
Matplotlib, FPDF2, Multithreading, Concurrency, and all 12 APP Syllabus Units.
"""
import io
import os
import subprocess
import sys
from datetime import datetime

from flask import (
    Flask,
    Response,
    jsonify,
    render_template,
    request,
    send_file,
    session,
)

from config import BASE_DIR, Config
from database.mongodb_db import MongoDBService
from database.sqlite_db import SQLiteDatabase
from models.assignment import Assignment
from models.student import AcademicRecord, Student
from models.study_session import StudySession
from models.subject import Subject
from modules.assignment_manager import AssignmentManager
from modules.demo_data import load_demo_data, reset_demo_data
from modules.exceptions import StudyPlannerError
from modules.performance_analyzer import PerformanceAnalyzer
from modules.recommendations import RecommendationEngine
from modules.reports_generator import ReportsGenerator
from modules.study_planner import StudyPlanner
from syllabus_demos import execute_unit_demo, get_unit_metadata_list


def create_app(test_config: dict | None = None) -> Flask:
    """Application factory for creating configured Flask instances."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.config["DATA_DIR"], exist_ok=True)
    os.makedirs(app.config["REPORTS_DIR"], exist_ok=True)

    db = SQLiteDatabase(
        db_path=app.config["DATABASE_PATH"],
        schema_path=app.config["SCHEMA_PATH"],
    )
    mongo_service = MongoDBService(
        uri=app.config.get("MONGODB_URI", ""),
        db_name=app.config.get("MONGODB_DB_NAME", "smart_study_planner"),
    )
    reports_gen = ReportsGenerator(reports_dir=app.config["REPORTS_DIR"])

    # Auto-seed Rahul Sharma demo profile on first launch if database is empty
    if not db.get_all_students() and not app.config.get("TESTING", False):
        load_demo_data(db)

    def get_active_student() -> dict | None:
        students = db.get_all_students()
        if not students:
            return None
        active_id = session.get("student_id")
        if active_id:
            found = db.get_student_by_id(active_id)
            if found:
                return found
        session["student_id"] = students[0]["student_id"]
        return students[0]

    def build_student_context(student_id: int) -> dict:
        student = db.get_student_by_id(student_id)
        if not student:
            return {}
        subjects = db.get_subjects(student_id)
        marks = db.get_marks(student_id)
        assignments = db.get_assignments(student_id)
        sessions = db.get_study_sessions(student_id)
        activities = db.get_recent_activities(student_id, limit=8)

        perf = PerformanceAnalyzer(
            marks,
            weak_threshold=app.config["WEAK_SUBJECT_THRESHOLD"],
            strong_threshold=app.config["STRONG_SUBJECT_THRESHOLD"],
        ).analyze_overall()
        assign_info = AssignmentManager(assignments).enrich()
        planner = StudyPlanner(subjects, marks, sessions)
        study_stats = planner.get_study_hours_stats(
            daily_target=student.get("daily_target_hours", 4.0)
        )
        weekly_cal = planner.get_weekly_calendar()
        suggestions = planner.suggest_weak_subject_allocation()
        recommendations = RecommendationEngine(perf, assign_info, study_stats).generate()

        return {
            "student": student,
            "subjects": subjects,
            "marks": marks,
            "performance": perf,
            "assignments_info": assign_info,
            "sessions": sessions,
            "study_stats": study_stats,
            "weekly_calendar": weekly_cal,
            "weak_suggestions": suggestions,
            "recommendations": recommendations,
            "activities": activities,
        }

    def maybe_log_mongo(action: str, payload: dict) -> None:
        status = mongo_service.get_status()
        if status["connected"]:
            try:
                mongo_service.insert_document(
                    "StudyActivityLogs", {"action": action, **payload}
                )
            except Exception:
                pass

    @app.context_processor
    def inject_globals():
        return {
            "active_student": get_active_student(),
            "all_students": db.get_all_students(),
            "mongo_status": mongo_service.get_status(),
        }

    # -------------------- PAGE ROUTES --------------------

    @app.route("/")
    def dashboard_page():
        return render_template("dashboard.html", active_page="dashboard")

    @app.route("/planner")
    def planner_page():
        return render_template("planner.html", active_page="planner")

    @app.route("/assignments")
    def assignments_page():
        return render_template("assignments.html", active_page="assignments")

    @app.route("/performance")
    def performance_page():
        return render_template("performance.html", active_page="performance")

    @app.route("/tracker")
    def tracker_page():
        return render_template("tracker.html", active_page="tracker")

    @app.route("/recommendations")
    def recommendations_page():
        return render_template("recommendations.html", active_page="recommendations")

    @app.route("/reports")
    def reports_page():
        return render_template("reports.html", active_page="reports")

    @app.route("/concepts")
    def concepts_page():
        return render_template("concepts.html", active_page="concepts")

    @app.route("/presentation")
    def presentation_page():
        return render_template("presentation.html", active_page="presentation")

    # -------------------- STUDENT & DEMO API --------------------

    @app.route("/api/students", methods=["GET", "POST"])
    def api_students():
        if request.method == "GET":
            return jsonify({"students": db.get_all_students(), "active": get_active_student()})

        data = request.get_json(silent=True) or {}
        try:
            student = Student(
                name=data.get("name", ""),
                roll_number=data.get("roll_number", ""),
                semester=int(data.get("semester", 3)),
                branch=data.get("branch", "Computer Science & Engineering"),
                email=data.get("email", ""),
                daily_target_hours=float(data.get("daily_target_hours", 4.0)),
            )
            if db.get_student_by_roll(student.roll_number):
                return jsonify({"error": f"Roll number '{student.roll_number}' already exists."}), 400
            sid = db.create_student(
                roll_number=student.roll_number,
                name=student.name,
                email=student.email,
                semester=student.semester,
                branch=student.branch,
                daily_target_hours=student.daily_target_hours,
                is_demo=0,
            )
            session["student_id"] = sid
            db.log_activity(sid, "PROFILE", f"Registered student {student.name} ({student.roll_number}).")
            return jsonify({"message": "Student registered successfully.", "student_id": sid}), 201
        except (StudyPlannerError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/students/select", methods=["POST"])
    def api_select_student():
        data = request.get_json(silent=True) or {}
        sid = data.get("student_id")
        if not sid or not db.get_student_by_id(int(sid)):
            return jsonify({"error": "Student not found."}), 404
        session["student_id"] = int(sid)
        return jsonify({"message": "Switched active student.", "student_id": int(sid)})

    @app.route("/api/demo/load", methods=["POST"])
    def api_load_demo():
        sid = load_demo_data(db)
        session["student_id"] = sid
        maybe_log_mongo("DEMO_LOAD", {"student_id": sid, "name": "Rahul Sharma"})
        return jsonify({"message": "Demo data loaded for Rahul Sharma.", "student_id": sid})

    @app.route("/api/demo/reset", methods=["POST"])
    def api_reset_demo():
        counts = reset_demo_data(db)
        session.pop("student_id", None)
        remaining = db.get_all_students()
        if remaining:
            session["student_id"] = remaining[0]["student_id"]
        return jsonify({"message": "Demo data removed.", "deleted": counts})

    # -------------------- DASHBOARD API --------------------

    @app.route("/api/dashboard", methods=["GET"])
    def api_dashboard():
        student = get_active_student()
        if not student:
            return jsonify({"empty": True, "message": "No student profile found. Load Demo Data or register a student."})
        ctx = build_student_context(student["student_id"])
        today_str = datetime.today().strftime("%Y-%m-%d")
        today_sessions = [s for s in ctx["sessions"] if s["session_date"] == today_str]
        return jsonify(
            {
                "empty": False,
                "student": ctx["student"],
                "kpis": {
                    "total_subjects": len(ctx["subjects"]),
                    "total_study_hours": ctx["study_stats"]["total_completed_hours"],
                    "weekly_study_hours": ctx["study_stats"]["weekly_hours"],
                    "completed_assignments": ctx["assignments_info"]["completed_count"],
                    "pending_assignments": ctx["assignments_info"]["pending_count"],
                    "overdue_assignments": ctx["assignments_info"]["overdue_count"],
                    "overall_percentage": ctx["performance"]["overall_percentage"],
                    "average_marks": ctx["performance"]["average_marks"],
                    "overall_grade": ctx["performance"]["overall_grade"],
                },
                "today_sessions": today_sessions,
                "upcoming_deadlines": ctx["assignments_info"]["upcoming"][:5],
                "overdue_deadlines": ctx["assignments_info"]["overdue"],
                "approaching_warnings": ctx["assignments_info"]["approaching_warnings"],
                "performance": ctx["performance"],
                "weekly_calendar": ctx["weekly_calendar"],
                "study_stats": ctx["study_stats"],
                "activities": ctx["activities"],
                "recommendations": ctx["recommendations"][:4],
            }
        )

    # -------------------- SUBJECTS API --------------------

    @app.route("/api/subjects", methods=["GET", "POST"])
    def api_subjects():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        sid = student["student_id"]
        if request.method == "GET":
            return jsonify({"subjects": db.get_subjects(sid)})

        data = request.get_json(silent=True) or {}
        try:
            subj = Subject(
                subject_name=data.get("subject_name", ""),
                subject_code=data.get("subject_code", "SUB101"),
                student_id=sid,
                credits=int(data.get("credits", 4)),
                weekly_target_hours=float(data.get("weekly_target_hours", 5.0)),
            )
            subject_id = db.create_subject(
                student_id=sid,
                subject_code=subj.subject_code,
                subject_name=subj.subject_name,
                credits=subj.credits,
                weekly_target_hours=subj.weekly_target_hours,
            )
            db.log_activity(sid, "SUBJECT", f"Added subject {subj.subject_name} ({subj.subject_code}).")
            return jsonify({"message": "Subject added.", "subject_id": subject_id}), 201
        except (StudyPlannerError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/subjects/<int:subject_id>", methods=["DELETE"])
    def api_delete_subject(subject_id: int):
        if db.delete_subject(subject_id):
            return jsonify({"message": "Subject deleted."})
        return jsonify({"error": "Subject not found."}), 404

    # -------------------- STUDY SESSIONS & PLANNER API --------------------

    @app.route("/api/sessions", methods=["GET", "POST"])
    def api_sessions():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        sid = student["student_id"]
        if request.method == "GET":
            ctx = build_student_context(sid)
            return jsonify(
                {
                    "sessions": ctx["sessions"],
                    "weekly_calendar": ctx["weekly_calendar"],
                    "weak_suggestions": ctx["weak_suggestions"],
                    "subjects": ctx["subjects"],
                }
            )

        data = request.get_json(silent=True) or {}
        try:
            sess = StudySession(
                student_id=sid,
                subject_id=int(data.get("subject_id", 0)),
                session_date=data.get("session_date", datetime.today().strftime("%Y-%m-%d")),
                start_time=data.get("start_time", "17:00"),
                duration_hours=float(data.get("duration_hours", 1.5)),
                planned_hours=float(data.get("planned_hours", data.get("duration_hours", 1.5))),
                topic=data.get("topic", ""),
                status=data.get("status", "Planned"),
            )
            new_id = db.create_study_session(
                student_id=sid,
                subject_id=sess.subject_id,
                session_date=sess.session_date,
                start_time=sess.start_time,
                duration_hours=sess.duration_hours,
                planned_hours=sess.planned_hours,
                topic=sess.topic,
                status=sess.status,
            )
            subj = db.get_subject_by_id(sess.subject_id)
            sname = subj["subject_name"] if subj else "Subject"
            db.log_activity(sid, "STUDY", f"Scheduled {sess.duration_hours}h for {sname} on {sess.session_date}.")
            maybe_log_mongo("SESSION_CREATED", {"student_id": sid, "subject": sname, "hours": sess.duration_hours})
            return jsonify({"message": "Study session saved.", "session_id": new_id}), 201
        except (StudyPlannerError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/sessions/<int:session_id>", methods=["PUT", "DELETE"])
    def api_session_item(session_id: int):
        if request.method == "DELETE":
            if db.delete_study_session(session_id):
                return jsonify({"message": "Study session deleted."})
            return jsonify({"error": "Session not found."}), 404

        data = request.get_json(silent=True) or {}
        try:
            if "duration_hours" in data and float(data["duration_hours"]) <= 0:
                return jsonify({"error": "Duration hours must be greater than 0."}), 400
            if db.update_study_session(session_id, **data):
                return jsonify({"message": "Study session updated."})
            return jsonify({"error": "Session not found or no valid fields."}), 404
        except (StudyPlannerError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/planner/suggest", methods=["GET"])
    def api_planner_suggest():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        hours = float(request.args.get("hours", 24.0))
        sid = student["student_id"]
        planner = StudyPlanner(
            db.get_subjects(sid), db.get_marks(sid), db.get_study_sessions(sid)
        )
        return jsonify({"suggestions": planner.suggest_weak_subject_allocation(hours)})

    # -------------------- ASSIGNMENTS API --------------------

    @app.route("/api/assignments", methods=["GET", "POST"])
    def api_assignments():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        sid = student["student_id"]
        if request.method == "GET":
            info = AssignmentManager(db.get_assignments(sid)).enrich()
            info["subjects"] = db.get_subjects(sid)
            return jsonify(info)

        data = request.get_json(silent=True) or {}
        try:
            assign = Assignment(
                student_id=sid,
                subject_id=int(data.get("subject_id", 0)),
                title=data.get("title", ""),
                due_date=data.get("due_date", ""),
                priority=data.get("priority", "Medium"),
                status=data.get("status", "Pending"),
                description=data.get("description", ""),
            )
            aid = db.create_assignment(
                student_id=sid,
                subject_id=assign.subject_id,
                title=assign.title,
                due_date=assign.due_date,
                priority=assign.priority,
                status=assign.status,
                description=assign.description,
            )
            db.log_activity(sid, "ASSIGNMENT", f"Added assignment '{assign.title}' (due {assign.due_date}).")
            return jsonify({"message": "Assignment added.", "assignment_id": aid}), 201
        except (StudyPlannerError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/assignments/<int:assignment_id>", methods=["PUT", "DELETE"])
    def api_assignment_item(assignment_id: int):
        if request.method == "DELETE":
            if db.delete_assignment(assignment_id):
                return jsonify({"message": "Assignment deleted."})
            return jsonify({"error": "Assignment not found."}), 404

        data = request.get_json(silent=True) or {}
        try:
            if "due_date" in data:
                Assignment._validate_date(data["due_date"])
            if db.update_assignment(assignment_id, **data):
                return jsonify({"message": "Assignment updated."})
            return jsonify({"error": "Assignment not found."}), 404
        except (StudyPlannerError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    # -------------------- MARKS & PERFORMANCE API --------------------

    @app.route("/api/marks", methods=["GET", "POST"])
    def api_marks():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        sid = student["student_id"]
        if request.method == "GET":
            perf = PerformanceAnalyzer(db.get_marks(sid)).analyze_overall()
            perf["subjects_list"] = db.get_subjects(sid)
            return jsonify(perf)

        data = request.get_json(silent=True) or {}
        try:
            subject_id = data.get("subject_id")
            subject_name = str(data.get("subject_name", "")).strip()
            if not subject_id and subject_name:
                # Auto-create subject if entered by name
                existing_subjs = {s["subject_name"].lower(): s for s in db.get_subjects(sid)}
                if subject_name.lower() in existing_subjs:
                    subject_id = existing_subjs[subject_name.lower()]["subject_id"]
                else:
                    code = "".join(c for c in subject_name.upper() if c.isalpha())[:3] + "301"
                    subject_id = db.create_subject(sid, code, subject_name)
            subject = db.get_subject_by_id(int(subject_id))
            if not subject:
                return jsonify({"error": "Valid subject is required."}), 400

            rec = AcademicRecord(
                student_id=sid,
                subject_name=subject["subject_name"],
                internal_marks=float(data.get("internal_marks", 0)),
                assignment_marks=float(data.get("assignment_marks", 0)),
                test_marks=float(data.get("test_marks", 0)),
                max_marks=float(data.get("max_marks", 100)),
                record_date=data.get("exam_date") or datetime.today().strftime("%Y-%m-%d"),
            )
            mid = db.create_or_update_mark(
                student_id=sid,
                subject_id=subject["subject_id"],
                internal_marks=rec.internal_marks,
                assignment_marks=rec.assignment_marks,
                test_marks=rec.test_marks,
                max_marks=rec.max_marks,
                exam_date=rec.record_date,
            )
            db.log_activity(sid, "MARKS", f"Updated marks for {subject['subject_name']}: {rec.percentage()}% ({rec.grade()}).")
            return jsonify({"message": "Marks saved.", "mark_id": mid, "record": rec.to_dict()}), 201
        except (StudyPlannerError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/marks/<int:mark_id>", methods=["DELETE"])
    def api_delete_mark(mark_id: int):
        if db.delete_mark(mark_id):
            return jsonify({"message": "Mark record deleted."})
        return jsonify({"error": "Mark record not found."}), 404

    @app.route("/api/performance/analysis", methods=["GET"])
    def api_performance_analysis():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        sid = student["student_id"]
        perf = PerformanceAnalyzer(db.get_marks(sid)).analyze_overall()
        perf["subjects_list"] = db.get_subjects(sid)
        return jsonify(perf)

    # -------------------- TRACKER & RECOMMENDATIONS API --------------------

    @app.route("/api/tracker/stats", methods=["GET"])
    def api_tracker_stats():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        sid = student["student_id"]
        planner = StudyPlanner(
            db.get_subjects(sid), db.get_marks(sid), db.get_study_sessions(sid)
        )
        stats = planner.get_study_hours_stats(student.get("daily_target_hours", 4.0))
        return jsonify(
            {
                "stats": stats,
                "sessions": db.get_study_sessions(sid),
                "subjects": db.get_subjects(sid),
            }
        )

    @app.route("/api/recommendations", methods=["GET"])
    def api_recommendations():
        student = get_active_student()
        if not student:
            return jsonify({"recommendations": []})
        ctx = build_student_context(student["student_id"])
        return jsonify(
            {
                "recommendations": ctx["recommendations"],
                "weak_suggestions": ctx["weak_suggestions"],
            }
        )

    # -------------------- REPORTS API --------------------

    @app.route("/api/reports/summary", methods=["GET"])
    def api_reports_summary():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        ctx = build_student_context(student["student_id"])
        report = reports_gen.build_report_data(
            ctx["student"], ctx["performance"], ctx["assignments_info"], ctx["study_stats"]
        )
        return jsonify(report)

    @app.route("/api/reports/export/csv", methods=["GET"])
    def api_export_csv():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        ctx = build_student_context(student["student_id"])
        report = reports_gen.build_report_data(
            ctx["student"], ctx["performance"], ctx["assignments_info"], ctx["study_stats"]
        )
        csv_text = reports_gen.export_csv(report)
        filename = f"academic_report_{student['roll_number']}.csv"
        return Response(
            csv_text,
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )

    @app.route("/api/reports/export/pdf", methods=["GET"])
    def api_export_pdf():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        ctx = build_student_context(student["student_id"])
        report = reports_gen.build_report_data(
            ctx["student"], ctx["performance"], ctx["assignments_info"], ctx["study_stats"]
        )
        pdf_bytes = reports_gen.export_pdf(report)
        filename = f"academic_report_{student['roll_number']}.pdf"
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=filename,
        )

    @app.route("/api/reports/chart.png", methods=["GET"])
    def api_reports_chart_png():
        student = get_active_student()
        if not student:
            return jsonify({"error": "No active student selected."}), 400
        ctx = build_student_context(student["student_id"])
        chart_path = reports_gen.generate_matplotlib_chart(
            student["student_id"], ctx["performance"]["subjects"]
        )
        return send_file(chart_path, mimetype="image/png")

    # -------------------- APP SYLLABUS CODE LAB & PRESENTATION API --------------------

    @app.route("/api/concepts/units", methods=["GET"])
    def api_concepts_units():
        units = get_unit_metadata_list()
        # Ensure Unit 12 reflects live mongo_service status
        units[-1] = execute_unit_demo(12, mongo_service=mongo_service)
        return jsonify({"units": units})

    @app.route("/api/concepts/run/<int:unit_number>", methods=["POST"])
    def api_concepts_run(unit_number: int):
        custom_input = request.get_json(silent=True) or {}
        try:
            result = execute_unit_demo(
                unit_number, custom_input=custom_input, mongo_service=mongo_service
            )
            return jsonify(result)
        except Exception as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/mongodb/config", methods=["GET", "POST"])
    def api_mongodb_config():
        if request.method == "POST":
            data = request.get_json(silent=True) or {}
            uri = data.get("mongodb_uri", "")
            db_name = data.get("database_name", "smart_study_planner")
            mongo_service.set_uri(uri, db_name)
        return jsonify(mongo_service.get_status())

    @app.route("/api/tests/run", methods=["POST"])
    def api_run_tests():
        """Execute actual pytest test suite and return live results for Faculty Presentation."""
        tests_dir = os.path.join(BASE_DIR, "tests")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", tests_dir, "-v", "--tb=short"],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            timeout=60,
        )
        return jsonify(
            {
                "returncode": proc.returncode,
                "passed": proc.returncode == 0,
                "output": (proc.stdout + "\n" + proc.stderr).strip(),
            }
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
