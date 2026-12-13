from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Form, Request
from sqlmodel import Session

from app.db import get_session
from app.models import Wellbeing
from app.services.dashboard import build_context
from app.templating import templates

router = APIRouter(prefix="/wellbeing")


@router.post("/{field}")
def update_wellbeing(
    field: Literal["mood", "energy", "hydrated", "walked"],
    request: Request,
    value: int = Form(0, ge=0, le=5),
    session: Session = Depends(get_session),
):
    today = date.today()
    wb = session.get(Wellbeing, today) or Wellbeing(day=today)
    if field in ("mood", "energy"):
        # clicking the current value again clears it
        setattr(wb, field, None if getattr(wb, field) == value else value)
    else:
        setattr(wb, field, not getattr(wb, field))  # checkboxes toggle
    session.add(wb)
    session.commit()
    response = templates.TemplateResponse(
        request, "partials/wellbeing.html", build_context(session)
    )
    response.headers["HX-Trigger"] = "data-changed"
    return response
