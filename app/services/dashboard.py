"""Collects everything the dashboard shows into one dict for the templates."""

from collections import defaultdict
from datetime import date, datetime, timedelta

from sqlmodel import Session, select

from app.config import settings
from app.models import FocusSession, Task, Wellbeing
from app.services import stats
from app.services.git_stats import commits_since, repo_paths
from app.services.plan_io import get_phases, get_plan


def greeting(now: datetime) -> str:
    if now.hour < 12:
        return "Good morning"
    if now.hour < 18:
        return "Good afternoon"
    return "Good evening"


def build_context(session: Session, today: date | None = None) -> dict:
    today = today or date.today()
    goal = settings.daily_focus_goal_min

    focus_rows = session.exec(select(FocusSession)).all()
    minutes_by_day: dict[date, int] = defaultdict(int)
    for row in focus_rows:
        minutes_by_day[row.day] += row.minutes
    active_days = {d for d, m in minutes_by_day.items() if m > 0}

    plan = get_plan(session)
    phases = get_phases(session)
    overall = round(sum(p.progress for p in phases) / len(phases)) if phases else 0

    if phases:
        start = min(p.start_date for p in phases)
        end = max(p.end_date for p in phases)
        total_days = (end - start).days + 1
        journey = {
            "day": min(max((today - start).days + 1, 0), total_days),
            "total": total_days,
            "remaining": max((end - today).days, 0),
            "end": end,
        }
    else:  # no plan yet: show the last few months of activity
        start = (today.replace(day=1) - timedelta(days=120)).replace(day=1)
        end = today
        journey = None

    tasks = session.exec(select(Task).where(Task.day == today).order_by(Task.id)).all()
    wellbeing = session.get(Wellbeing, today) or Wellbeing(day=today)

    week = stats.week_days(today)
    week_rows = [r for r in focus_rows if week[0] <= r.day <= week[-1]]
    week_tasks_done = session.exec(
        select(Task).where(Task.day >= week[0], Task.day <= week[-1], Task.done)
    ).all()

    today_rows = [r for r in focus_rows if r.day == today]
    today_minutes = sum(r.minutes for r in today_rows)

    repos = repo_paths(settings.git_repos)
    commits_week = commits_since(week[0], repos) if repos else None
    commits_today = commits_since(today, repos) if repos else None

    week_view = []
    for d in week:
        if d in active_days:
            status = "done"
        elif d == today:
            status = "today"
        elif d > today:
            status = "future"
        else:
            status = "missed"
        week_view.append({"date": d, "status": status})

    return {
        "settings": settings,
        "today": today,
        "greeting": greeting(datetime.now()),
        "plan": plan,
        "journey": journey,
        "heatmap": stats.heatmap(minutes_by_day, start, end, today, goal),
        "streak": stats.current_streak(active_days, today),
        "longest_streak": stats.longest_streak(active_days),
        "overall": overall,
        "phases": phases,
        "tasks": tasks,
        "task_minutes": sum(t.est_minutes for t in tasks),
        "wellbeing": wellbeing,
        "today_sessions": len(today_rows),
        "today_minutes": today_minutes,
        "daily_goal_pct": min(100, round(100 * today_minutes / goal)) if goal else 0,
        "week": week_view,
        "week_stats": {
            "focus_minutes": sum(r.minutes for r in week_rows),
            "sessions": len(week_rows),
            "tasks_done": len(week_tasks_done),
            "commits": commits_week,
        },
        "commits_today": commits_today,
    }


def context_for_ai(ctx: dict) -> str:
    """A short plain-text summary of today's state, sent to the model as context."""
    plan, journey = ctx["plan"], ctx["journey"]
    tasks = "; ".join(f"[{'x' if t.done else ' '}] {t.title}" for t in ctx["tasks"])
    lines = [
        f"Today is {ctx['today']:%A %d %B %Y}.",
        f"Plan: {plan.title}. Goal: {plan.goal or 'not set'}." if plan else "No plan loaded yet.",
        f"Day {journey['day']} of {journey['total']} of the plan." if journey else "",
        f"Daily study budget: {settings.daily_focus_goal_min} min.",
        f"Focus today: {ctx['today_minutes']} min in {ctx['today_sessions']} sessions.",
        f"Current streak: {ctx['streak']} days.",
        "Stages: " + ("; ".join(f"{p.title} {p.progress}%" for p in ctx["phases"]) or "none"),
        "Today's tasks: " + (tasks or "none yet"),
    ]
    wb = ctx["wellbeing"]
    if wb.mood or wb.energy:
        lines.append(f"Mood {wb.mood}/5, energy {wb.energy}/5.")
    return "\n".join(line for line in lines if line)
