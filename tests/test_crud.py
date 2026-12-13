from sqlmodel import select

from app.models import Task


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
