"""
Smart Study Planner module.
Manages schedules and computes rule-based study time allocation for weak subjects.
"""
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any


class StudyPlanner:
    """Computes weekly calendar groupings and weak-subject study hour suggestions."""

    def __init__(
        self,
        subjects: list[dict[str, Any]],
        marks: list[dict[str, Any]],
        sessions: list[dict[str, Any]],
    ):
        self.subjects = subjects
        self.marks = marks
        self.sessions = sessions

    def suggest_weak_subject_allocation(
        self, available_weekly_hours: float = 24.0
    ) -> list[dict[str, Any]]:
        """
        Allocate weekly study hours inversely proportional to subject performance
        so weak subjects receive higher study time recommendations.
        """
        if not self.subjects:
            return []

        marks_by_subject = {m["subject_id"]: m for m in self.marks}
        weights = []
        for subj in self.subjects:
            m = marks_by_subject.get(subj["subject_id"])
            if m and float(m["max_marks"]) > 0:
                total = float(m["internal_marks"]) + float(m["assignment_marks"]) + float(m["test_marks"])
                pct = (total / float(m["max_marks"])) * 100.0
            else:
                pct = 65.0
            # Lower percentage -> higher deficiency weight
            deficiency = max(10.0, 105.0 - pct)
            weights.append((subj, round(pct, 2), deficiency))

        total_weight = sum(w[2] for w in weights) or 1.0
        suggestions = []
        for subj, pct, weight in weights:
            recommended_hours = round((weight / total_weight) * float(available_weekly_hours), 1)
            priority = "High" if pct < 60.0 else ("Medium" if pct < 75.0 else "Normal")
            suggestions.append(
                {
                    "subject_id": subj["subject_id"],
                    "subject_name": subj["subject_name"],
                    "subject_code": subj["subject_code"],
                    "current_percentage": pct,
                    "current_target_hours": subj["weekly_target_hours"],
                    "suggested_weekly_hours": recommended_hours,
                    "priority": priority,
                    "reason": (
                        f"Score {pct}% (<60%) — needs intensive practice"
                        if pct < 60.0
                        else f"Score {pct}% — maintain balanced revision"
                    ),
                }
            )
        suggestions.sort(key=lambda x: x["current_percentage"])
        return suggestions

    def get_weekly_calendar(self, reference_date_str: str | None = None) -> dict[str, Any]:
        """Group study sessions into a 7-day calendar (Mon-Sun)."""
        ref = (
            datetime.strptime(reference_date_str, "%Y-%m-%d").date()
            if reference_date_str
            else datetime.today().date()
        )
        monday = ref - timedelta(days=ref.weekday())
        days = []
        sessions_by_date = defaultdict(list)
        for s in self.sessions:
            sessions_by_date[s["session_date"]].append(s)

        for offset in range(7):
            d = monday + timedelta(days=offset)
            d_str = d.strftime("%Y-%m-%d")
            day_sessions = sorted(
                sessions_by_date.get(d_str, []), key=lambda x: x["start_time"]
            )
            days.append(
                {
                    "date": d_str,
                    "day_name": d.strftime("%A"),
                    "short_day": d.strftime("%a"),
                    "total_hours": round(
                        sum(float(x["duration_hours"]) for x in day_sessions), 2
                    ),
                    "completed_hours": round(
                        sum(
                            float(x["duration_hours"])
                            for x in day_sessions
                            if x["status"] == "Completed"
                        ),
                        2,
                    ),
                    "sessions": day_sessions,
                }
            )
        return {
            "week_start": monday.strftime("%Y-%m-%d"),
            "week_end": (monday + timedelta(days=6)).strftime("%Y-%m-%d"),
            "days": days,
        }

    def get_study_hours_stats(self, daily_target: float = 4.0) -> dict[str, Any]:
        """Compute daily, weekly, monthly, and planned vs actual study metrics."""
        today = datetime.today().date()
        week_start = today - timedelta(days=today.weekday())
        month_prefix = today.strftime("%Y-%m")

        today_str = today.strftime("%Y-%m-%d")
        daily_completed = 0.0
        weekly_completed = 0.0
        weekly_planned = 0.0
        monthly_completed = 0.0
        total_completed = 0.0
        total_planned = 0.0
        by_subject: dict[str, dict[str, float]] = defaultdict(
            lambda: {"planned": 0.0, "actual": 0.0}
        )
        daily_trend: dict[str, dict[str, float]] = defaultdict(
            lambda: {"planned": 0.0, "actual": 0.0}
        )

        for s in self.sessions:
            dur = float(s["duration_hours"])
            planned = float(s.get("planned_hours", dur))
            s_date = datetime.strptime(s["session_date"], "%Y-%m-%d").date()
            subj = s.get("subject_name", "General")

            total_planned += planned
            by_subject[subj]["planned"] += planned
            daily_trend[s["session_date"]]["planned"] += planned

            if s["status"] == "Completed":
                total_completed += dur
                by_subject[subj]["actual"] += dur
                daily_trend[s["session_date"]]["actual"] += dur
                if s["session_date"] == today_str:
                    daily_completed += dur
                if week_start <= s_date <= week_start + timedelta(days=6):
                    weekly_completed += dur
                if s["session_date"].startswith(month_prefix):
                    monthly_completed += dur

            if week_start <= s_date <= week_start + timedelta(days=6):
                weekly_planned += planned

        adherence = (
            round((total_completed / total_planned) * 100.0, 1)
            if total_planned > 0
            else 0.0
        )

        return {
            "daily_hours": round(daily_completed, 2),
            "weekly_hours": round(weekly_completed, 2),
            "weekly_planned_hours": round(weekly_planned, 2),
            "monthly_hours": round(monthly_completed, 2),
            "total_completed_hours": round(total_completed, 2),
            "total_planned_hours": round(total_planned, 2),
            "daily_target": float(daily_target),
            "adherence_percentage": adherence,
            "by_subject": [
                {
                    "subject": k,
                    "planned": round(v["planned"], 2),
                    "actual": round(v["actual"], 2),
                }
                for k, v in sorted(by_subject.items())
            ],
            "daily_trend": [
                {
                    "date": k,
                    "planned": round(v["planned"], 2),
                    "actual": round(v["actual"], 2),
                }
                for k, v in sorted(daily_trend.items())[-10:]
            ],
        }
