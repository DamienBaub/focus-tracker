from datetime import date, timedelta

from app.services import stats

TODAY = date(2027, 1, 15)


def days_back(*offsets: int) -> set[date]:
    return {TODAY - timedelta(days=n) for n in offsets}


def test_level():
    assert stats.level(0, 120) == 0
    assert stats.level(25, 120) == 1
    assert stats.level(75, 120) == 2
    assert stats.level(120, 120) == 3


def test_streak_counts_today():
    assert stats.current_streak(days_back(0, 1, 2), TODAY) == 3


def test_streak_survives_until_today_is_done():
    assert stats.current_streak(days_back(1, 2), TODAY) == 2


def test_streak_breaks_on_a_gap():
    assert stats.current_streak(days_back(0, 2, 3), TODAY) == 1


def test_longest_streak():
    assert stats.longest_streak(days_back(0, 1, 5, 6, 7, 8)) == 4
    assert stats.longest_streak(set()) == 0


def test_week_starts_on_monday():
    week = stats.week_days(TODAY)
    assert week[0].weekday() == 0 and len(week) == 7 and TODAY in week


def test_heatmap_has_a_row_per_month():
    rows = stats.heatmap({}, date(2026, 12, 1), date(2027, 7, 20), TODAY, 120)
    assert [r["label"] for r in rows] == ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul"]
    february = rows[2]["cells"]
    assert february[27] is not None and february[28] is None  # 2027 is not a leap year
