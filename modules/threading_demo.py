"""
Threads and Multithreading module (Unit 9).
Implements three real Python threads synchronized with threading.Lock:
- Thread 1 (DeadlineMonitorThread): checks upcoming & overdue assignment deadlines
- Thread 2 (PerformanceStatsThread): calculates student performance statistics
- Thread 3 (ReminderGeneratorThread): builds study reminders from weak subjects & sessions
"""
import threading
import time
from datetime import datetime
from typing import Any


def run_multithreaded_analysis(
    assignments: list[dict[str, Any]],
    marks: list[dict[str, Any]],
    sessions: list[dict[str, Any]],
) -> dict[str, Any]:
    """Execute 3 concurrent daemon/worker threads and return thread execution logs + results."""
    lock = threading.Lock()
    execution_logs: list[dict[str, Any]] = []
    results: dict[str, Any] = {}

    def log_event(thread_name: str, status: str, detail: str) -> None:
        with lock:
            execution_logs.append(
                {
                    "thread_name": thread_name,
                    "thread_ident": threading.get_ident(),
                    "status": status,
                    "detail": detail,
                    "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
                }
            )

    def monitor_deadlines() -> None:
        t_name = threading.current_thread().name
        log_event(t_name, "RUNNING", f"Scanning {len(assignments)} assignments for deadlines.")
        time.sleep(0.05)
        today = datetime.today().date()
        urgent = []
        for a in assignments:
            if a.get("status") != "Completed":
                due = datetime.strptime(a["due_date"], "%Y-%m-%d").date()
                days_left = (due - today).days
                if days_left <= 3:
                    urgent.append(
                        {"title": a["title"], "due_date": a["due_date"], "days_left": days_left}
                    )
        with lock:
            results["deadline_alerts"] = urgent
        log_event(t_name, "COMPLETED", f"Found {len(urgent)} urgent/overdue deadline(s).")

    def compute_performance_stats() -> None:
        t_name = threading.current_thread().name
        log_event(t_name, "RUNNING", f"Computing averages across {len(marks)} mark record(s).")
        time.sleep(0.05)
        pcts = []
        weak = []
        for m in marks:
            max_m = float(m.get("max_marks", 100.0))
            tot = float(m["internal_marks"]) + float(m["assignment_marks"]) + float(m["test_marks"])
            pct = round((tot / max_m) * 100.0, 2) if max_m > 0 else 0.0
            pcts.append(pct)
            if pct < 60.0:
                weak.append({"subject": m.get("subject_name", "Unknown"), "percentage": pct})
        avg_pct = round(sum(pcts) / len(pcts), 2) if pcts else 0.0
        with lock:
            results["performance_stats"] = {
                "overall_percentage": avg_pct,
                "subjects_analyzed": len(pcts),
                "weak_subjects": weak,
            }
        log_event(t_name, "COMPLETED", f"Computed overall average: {avg_pct}%.")

    def generate_study_reminders() -> None:
        t_name = threading.current_thread().name
        log_event(t_name, "RUNNING", f"Evaluating {len(sessions)} study session(s) for reminders.")
        time.sleep(0.05)
        planned = [s for s in sessions if s.get("status") == "Planned"]
        reminders = [
            f"Scheduled {s.get('subject_name', 'Study')} on {s['session_date']} at {s['start_time']} ({s['duration_hours']}h)"
            for s in planned[:5]
        ]
        with lock:
            results["study_reminders"] = reminders
        log_event(t_name, "COMPLETED", f"Generated {len(reminders)} study reminder(s).")

    t1 = threading.Thread(target=monitor_deadlines, name="DeadlineMonitorThread")
    t2 = threading.Thread(target=compute_performance_stats, name="PerformanceStatsThread")
    t3 = threading.Thread(target=generate_study_reminders, name="ReminderGeneratorThread")

    threads = [t1, t2, t3]
    thread_summary = []

    for t in threads:
        t.start()
    for t in threads:
        t.join()
        thread_summary.append({"name": t.name, "alive_after_join": t.is_alive(), "status": "Finished"})

    return {
        "threads": thread_summary,
        "execution_logs": execution_logs,
        "results": results,
    }
