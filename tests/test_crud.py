from sqlmodel import select

from app.models import FocusSession, Task
from app.services import assistant


def test_add_edit_toggle_delete_task(client, session):
    response = client.post("/tasks", data={"title": "Read a chapter", "est_minutes": 45})
    assert "Read a chapter" in response.text
    assert response.headers["HX-Trigger"] == "data-changed"
    task = session.exec(select(Task)).one()

    client.post(f"/tasks/{task.id}", data={"title": "Read two chapters", "est_minutes": 60})
    client.post(f"/tasks/{task.id}/toggle")
    session.refresh(task)
    assert (task.title, task.est_minutes, task.done) == ("Read two chapters", 60, True)

    client.delete(f"/tasks/{task.id}")
    assert session.exec(select(Task)).first() is None


def test_wellbeing_set_and_clear(client):
    assert "4 / 5" in client.post("/wellbeing/mood", data={"value": 4}).text
    assert "- / 5" in client.post("/wellbeing/mood", data={"value": 4}).text  # same value clears


def test_log_and_undo_focus_session(client, session):
    assert client.post("/focus", data={"minutes": 25}).status_code == 204
    assert session.exec(select(FocusSession)).one().minutes == 25
    assert "1 / 4 sessions" in client.get("/partials/focus_today").text

    assert client.delete("/focus/last").status_code == 204
    assert session.exec(select(FocusSession)).first() is None


def test_rejects_bad_focus_minutes(client):
    assert client.post("/focus", data={"minutes": 0}).status_code == 422


def test_chat_streams_model_output(client, with_plan, monkeypatch):
    async def fake_reply(message, context):
        assert "Test plan" in context
        yield "Hello "
        yield "Damien"

    monkeypatch.setattr(assistant, "stream_reply", fake_reply)
    response = client.post("/assistant/chat", json={"message": "hi"})
    assert response.text == "Hello Damien"
