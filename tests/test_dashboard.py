from datetime import date

from app.services.dashboard import build_context, context_for_ai


def test_dashboard_without_plan(session):
    ctx = build_context(session, today=date(2027, 1, 15))
    assert ctx["journey"] is None
    assert "No plan loaded yet." in context_for_ai(ctx)


def test_dashboard_with_plan(with_plan):
    ctx = build_context(with_plan, today=date(2027, 1, 15))
    assert ctx["journey"]["day"] == 15
    assert ctx["journey"]["total"] == 59
    assert [r["label"] for r in ctx["heatmap"]] == ["Jan", "Feb"]
    assert "Plan: Test plan." in context_for_ai(ctx)
