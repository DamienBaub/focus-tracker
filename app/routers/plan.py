import json
from datetime import date

from fastapi import APIRouter, Depends, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from pydantic import ValidationError
from sqlmodel import Session

from app.db import get_session
from app.models import Milestone, Phase, Plan
from app.services import plan_ai
from app.services.dashboard import build_context
from app.services.plan_io import PlanIn, clear_plan, export_plan, get_plan, import_plan
from app.templating import templates

router = APIRouter(prefix="/plan")

MAX_UPLOAD_BYTES = 2_000_000  # 2 MB is plenty for a plan


def render_editor(request: Request, session: Session):
    response = templates.TemplateResponse(
        request, "partials/plan_editor.html", build_context(session)
    )
    response.headers["HX-Trigger"] = "data-changed"
    return response


def render_preview(request: Request, plan_json: str = "", error: str = ""):
    return templates.TemplateResponse(
        request, "partials/plan_preview.html", {"plan_json": plan_json, "error": error}
    )


# ---- Page, import, export, reset ----


@router.get("")
def plan_page(request: Request, session: Session = Depends(get_session)):
    return templates.TemplateResponse(request, "plan.html", build_context(session))


@router.post("/preview")
async def preview(request: Request, file: UploadFile):
    """Read an uploaded file into plan JSON for you to check. Nothing is saved yet."""
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        return render_preview(request, error="That file is too big (max 2 MB).")
    name = file.filename or ""
    try:
        if name.lower().endswith(".json"):
            plan = PlanIn.model_validate_json(data)
        else:
            plan = await plan_ai.plan_from_text(plan_ai.extract_text(name, data))
    except (ValueError, ValidationError) as error:
        return render_preview(request, data.decode(errors="replace")[:20_000], str(error))
    except Exception as error:  # model server down, bad Word file, ...
        return render_preview(request, error=f"Could not read the file: {error}")
    return render_preview(request, plan.model_dump_json(indent=2))


@router.post("/import")
def import_json(request: Request, plan_json: str = Form(), session: Session = Depends(get_session)):
    try:
        plan = PlanIn.model_validate_json(plan_json)
    except ValidationError as error:
        return render_preview(request, plan_json, str(error))
    if not plan.stages:
        return render_preview(request, plan_json, "The plan needs at least one stage.")
    import_plan(session, plan)
    return Response(headers={"HX-Redirect": "/plan"})


@router.get("/export")
def export(session: Session = Depends(get_session)):
    body = json.dumps(export_plan(session).model_dump(mode="json"), indent=2)
    return Response(
        body,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="plan-{date.today()}.json"'},
    )


@router.delete("")
def delete_plan(session: Session = Depends(get_session)):
    clear_plan(session)
    return Response(headers={"HX-Redirect": "/plan"})


# ---- Plan title and goal ----


@router.post("/info")
def update_info(
    request: Request,
    title: str = Form(min_length=1, max_length=120),
    goal: str = Form("", max_length=2000),
    session: Session = Depends(get_session),
):
    plan = get_plan(session) or Plan()
    plan.title, plan.goal = title.strip(), goal.strip()
    session.add(plan)
    session.commit()
    return render_editor(request, session)


# ---- Stages ----


@router.post("/stages")
def create_stage(
    request: Request,
    title: str = Form(min_length=1, max_length=120),
    start_date: date = Form(),
    end_date: date = Form(),
    session: Session = Depends(get_session),
):
    if end_date < start_date:
        raise HTTPException(422, "End date is before start date")
    session.add(Phase(title=title.strip(), start_date=start_date, end_date=end_date))
    session.commit()
    return render_editor(request, session)


@router.post("/stages/{stage_id}")
def update_stage(
    stage_id: int,
    request: Request,
    title: str = Form(min_length=1, max_length=120),
    start_date: date = Form(),
    end_date: date = Form(),
    session: Session = Depends(get_session),
):
    phase = session.get(Phase, stage_id)
    if not phase:
        raise HTTPException(404)
    if end_date < start_date:
        raise HTTPException(422, "End date is before start date")
    phase.title, phase.start_date, phase.end_date = title.strip(), start_date, end_date
    session.commit()
    return render_editor(request, session)


@router.delete("/stages/{stage_id}")
def delete_stage(stage_id: int, request: Request, session: Session = Depends(get_session)):
    phase = session.get(Phase, stage_id)
    if phase:
        session.delete(phase)  # its milestones go too (cascade_delete)
        session.commit()
    return render_editor(request, session)


# ---- Milestones ----


@router.post("/stages/{stage_id}/milestones")
def create_milestone(
    stage_id: int,
    request: Request,
    title: str = Form(min_length=1, max_length=200),
    session: Session = Depends(get_session),
):
    if not session.get(Phase, stage_id):
        raise HTTPException(404)
    session.add(Milestone(phase_id=stage_id, title=title.strip()))
    session.commit()
    return render_editor(request, session)


@router.post("/milestones/{milestone_id}")
def update_milestone(
    milestone_id: int,
    request: Request,
    title: str = Form(min_length=1, max_length=200),
    session: Session = Depends(get_session),
):
    milestone = session.get(Milestone, milestone_id)
    if not milestone:
        raise HTTPException(404)
    milestone.title = title.strip()
    session.commit()
    return render_editor(request, session)


@router.post("/milestones/{milestone_id}/toggle")
def toggle_milestone(milestone_id: int, request: Request, session: Session = Depends(get_session)):
    milestone = session.get(Milestone, milestone_id)
    if not milestone:
        raise HTTPException(404)
    milestone.done = not milestone.done
    session.commit()
    return render_editor(request, session)


@router.delete("/milestones/{milestone_id}")
def delete_milestone(milestone_id: int, request: Request, session: Session = Depends(get_session)):
    milestone = session.get(Milestone, milestone_id)
    if milestone:
        session.delete(milestone)
        session.commit()
    return render_editor(request, session)
