from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session

from app.db import get_session
from app.services.dashboard import build_context
from app.templating import templates

router = APIRouter()

PARTIALS = {"progress", "roadmap_card", "focus_today", "week", "stats", "summary"}


def render(request: Request, session: Session, template: str):
    return templates.TemplateResponse(request, template, build_context(session))


@router.get("/")
def dashboard(request: Request, session: Session = Depends(get_session)):
    return render(request, session, "dashboard.html")


@router.get("/focus")
def focus_page(request: Request, session: Session = Depends(get_session)):
    return render(request, session, "focus.html")


@router.get("/learning")
def learning_page(request: Request, session: Session = Depends(get_session)):
    return render(request, session, "learning.html")


@router.get("/wellbeing")
def wellbeing_page(request: Request, session: Session = Depends(get_session)):
    return render(request, session, "wellbeing.html")


@router.get("/assistant")
def assistant_page(request: Request, session: Session = Depends(get_session)):
    return render(request, session, "assistant.html")


@router.get("/partials/{name}")
def partial(name: str, request: Request, session: Session = Depends(get_session)):
    """Re-render one card. HTMX calls this when data changes."""
    if name not in PARTIALS:
        raise HTTPException(404)
    return render(request, session, f"partials/{name}.html")
