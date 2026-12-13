from datetime import UTC, date, datetime

from fastapi import APIRouter, Depends, Form, Response
from sqlmodel import Session, select

from app.db import get_session
from app.models import FocusSession

router = APIRouter()


@router.post("/focus", status_code=204)
def log_focus(minutes: int = Form(gt=0, le=180), session: Session = Depends(get_session)):
    session.add(FocusSession(day=date.today(), finished_at=datetime.now(UTC), minutes=minutes))
    session.commit()
    return Response(status_code=204, headers={"HX-Trigger": "data-changed"})


@router.delete("/focus/last", status_code=204)
def undo_last_focus(session: Session = Depends(get_session)):
    """Remove today's most recent session, for when the timer ran by mistake."""
    last = session.exec(
        select(FocusSession)
        .where(FocusSession.day == date.today())
        .order_by(FocusSession.finished_at.desc())
    ).first()
    if last:
        session.delete(last)
        session.commit()
    return Response(status_code=204, headers={"HX-Trigger": "data-changed"})
