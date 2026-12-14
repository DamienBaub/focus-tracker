import json

import pytest
from pydantic import ValidationError
from sqlmodel import select

from app.models import Milestone, Phase, Plan
from app.services import plan_ai
from app.services.plan_io import PlanIn, export_plan, import_plan
from tests.conftest import EXAMPLE_PLAN


def test_milestones_can_be_plain_strings():
    plan = PlanIn.model_validate(EXAMPLE_PLAN)
    assert plan.stages[0].milestones[0].title == "One"


def test_stage_cannot_end_before_it_starts():
    bad = {"title": "X", "start_date": "2027-02-01", "end_date": "2027-01-01"}
    with pytest.raises(ValidationError):
        PlanIn.model_validate({"stages": [bad]})


def test_preview_json_file_saves_nothing(client, session):
    files = {"file": ("plan.json", json.dumps(EXAMPLE_PLAN), "application/json")}
    response = client.post("/plan/preview", files=files)
    assert "Save as my plan" in response.text
    assert session.exec(select(Phase)).first() is None


def test_import_replaces_the_plan(client, session, with_plan):
    new = {**EXAMPLE_PLAN, "title": "New plan", "stages": EXAMPLE_PLAN["stages"][:1]}
    response = client.post("/plan/import", data={"plan_json": json.dumps(new)})
    assert response.headers["HX-Redirect"] == "/plan"
    assert session.exec(select(Plan)).one().title == "New plan"
    assert len(session.exec(select(Phase)).all()) == 1


def test_import_shows_validation_errors(client):
    response = client.post("/plan/import", data={"plan_json": '{"stages": [{"title": ""}]}'})
    assert 'class="error"' in response.text


def test_stage_and_milestone_crud(client, session):
    client.post(
        "/plan/stages", data={"title": "S1", "start_date": "2027-01-01", "end_date": "2027-01-31"}
    )
    stage = session.exec(select(Phase)).one()

    client.post(f"/plan/stages/{stage.id}/milestones", data={"title": "M1"})
    milestone = session.exec(select(Milestone)).one()
    client.post(f"/plan/milestones/{milestone.id}", data={"title": "M1 renamed"})
    client.post(f"/plan/milestones/{milestone.id}/toggle")
    session.refresh(milestone)
    assert (milestone.title, milestone.done) == ("M1 renamed", True)

    client.post(
        f"/plan/stages/{stage.id}",
        data={"title": "S1 renamed", "start_date": "2027-01-01", "end_date": "2027-02-15"},
    )
    session.refresh(stage)
    assert stage.title == "S1 renamed" and stage.progress == 100

    client.delete(f"/plan/stages/{stage.id}")
    assert session.exec(select(Milestone)).first() is None  # deleted with its stage


def test_progress_moves_with_milestones(client, with_plan):
    milestone = with_plan.exec(select(Milestone)).first()
    client.post(f"/plan/milestones/{milestone.id}/toggle")
    assert "25%" in client.get("/partials/roadmap_card").text  # 1 of 4 milestones


def test_export_round_trip(client, with_plan):
    exported = client.get("/plan/export").json()
    assert PlanIn.model_validate(exported) == export_plan(with_plan)
    assert exported["stages"][0]["milestones"][0] == {"title": "One", "done": False}


def test_delete_plan(client, session, with_plan):
    client.delete("/plan")
    assert session.exec(select(Phase)).first() is None


def test_ai_reader_accepts_fenced_json_with_reasoning():
    answer = "<think>hmm {x}</think>```json\n" + json.dumps(EXAMPLE_PLAN) + "\n```"
    assert plan_ai.parse_plan_json(answer).title == "Test plan"


def test_preview_word_file_uses_the_model(client, monkeypatch):
    async def fake_plan_from_text(text):
        assert "Week 1" in text
        return PlanIn.model_validate(EXAMPLE_PLAN)

    monkeypatch.setattr(plan_ai, "plan_from_text", fake_plan_from_text)
    files = {"file": ("plan.md", b"# My plan\nWeek 1: basics", "text/markdown")}
    assert "Stage A" in client.post("/plan/preview", files=files).text


def test_preview_rejects_huge_files(client):
    files = {"file": ("plan.md", b"x" * 2_000_001, "text/markdown")}
    assert "too big" in client.post("/plan/preview", files=files).text


def test_failed_import_keeps_the_old_plan(session, with_plan, monkeypatch):
    def broken_add(obj):
        raise RuntimeError("crash while saving the new plan")

    monkeypatch.setattr(session, "add", broken_add)
    with pytest.raises(RuntimeError):
        import_plan(session, PlanIn.model_validate({**EXAMPLE_PLAN, "title": "New"}))
    monkeypatch.undo()
    session.rollback()
    assert session.exec(select(Plan)).one().title == "Test plan"
