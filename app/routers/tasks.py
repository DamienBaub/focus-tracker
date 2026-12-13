from datetime import date

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from sqlmodel import Session

from app.db import get_session
from app.models import Task
from app.services.dashboard import build_context
from app.templating import templates

router = APIRouter(prefix="/tasks")


def render_tasks(request: Request, session: Session):
    response = templates.TemplateResponse(request, "partials/tasks.html", build_context(session))
    response.headers["HX-Trigger"] = "data-changed"
    return response


@router.post("")
def add_task(
    request: Request,
    title: str = Form(min_length=1, max_length=120),
    est_minutes: int = Form(30, ge=5, le=240),
    session: Session = Depends(get_session),
):
    session.add(Task(day=date.today(), title=title.strip(), est_minutes=est_minutes))
    session.commit()
    return render_tasks(request, session)


@router.post("/{task_id}/toggle")
def toggle_task(task_id: int, request: Request, session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(404)
    task.done = not task.done
    session.commit()
    return render_tasks(request, session)


@router.post("/{task_id}")
def update_task(
    task_id: int,
    request: Request,
    title: str = Form(min_length=1, max_length=120),
    est_minutes: int = Form(ge=5, le=240),
    session: Session = Depends(get_session),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(404)
    task.title, task.est_minutes = title.strip(), est_minutes
    session.commit()
    return render_tasks(request, session)


@router.delete("/{task_id}")
def delete_task(task_id: int, request: Request, session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    if task:
        session.delete(task)
        session.commit()
    return render_tasks(request, session)
