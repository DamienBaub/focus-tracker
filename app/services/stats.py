"""Pure functions: no database, no web. Easy to test."""

from calendar import monthrange
from datetime import date, timedelta


def level(minutes: int, goal: int) -> int:
    """Heatmap colour level 0-3 for a day's focus minutes."""
    if minutes <= 0:
        return 0
    if minutes < goal / 2:
        return 1
    if minutes < goal:
        return 2
    return 3


def current_streak(active_days: set[date], today: date) -> int:
    """Consecutive active days ending today (or yesterday, if today isn't done yet)."""
    day = today if today in active_days else today - timedelta(days=1)
    streak = 0
    while day in active_days:
        streak += 1
        day -= timedelta(days=1)
    return streak


def longest_streak(active_days: set[date]) -> int:
    best = 0
    for day in active_days:
        if day - timedelta(days=1) in active_days:
            continue  # not the start of a run
        length = 1
        while day + timedelta(days=length) in active_days:
            length += 1
        best = max(best, length)
    return best


def week_days(today: date) -> list[date]:
    monday = today - timedelta(days=today.weekday())
    return [monday + timedelta(days=i) for i in range(7)]


def month_starts(start: date, end: date) -> list[date]:
    months = []
    current = start.replace(day=1)
    while current <= end:
        months.append(current)
        current = (current + timedelta(days=32)).replace(day=1)
    return months


def heatmap(minutes_by_day: dict[date, int], start: date, end: date, today: date, goal: int):
    """One row per month, one cell per day (1-31). Cells outside the month are None."""
    rows = []
    for first in month_starts(start, end):
        days_in_month = monthrange(first.year, first.month)[1]
        cells = []
        for n in range(1, 32):
            if n > days_in_month:
                cells.append(None)
                continue
            day = first.replace(day=n)
            minutes = minutes_by_day.get(day, 0)
            cells.append(
                {
                    "date": day,
                    "minutes": minutes,
                    "level": level(minutes, goal),
                    "future": day > today,
                    "outside": day < start or day > end,
                }
            )
        rows.append({"label": first.strftime("%b"), "cells": cells})
    return rows
