from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session

from app.db import get_session
from app.services.dashboard import build_context
from app.templating import templates

router = APIRouter()

PARTIALS = {"progress", "roadmap_card", "focus_today", "week", "stats", "summary"}


@router.get("/")
def dashboard(request: Request, session: Session = Depends(get_session)):
    return templates.TemplateResponse(request, "dashboard.html", build_context(session))


@router.get("/partials/{name}")
def partial(name: str, request: Request, session: Session = Depends(get_session)):
    """Re-render one dashboard card. HTMX calls this when data changes."""
    if name not in PARTIALS:
        raise HTTPException(404)
    return templates.TemplateResponse(request, f"partials/{name}.html", build_context(session))
