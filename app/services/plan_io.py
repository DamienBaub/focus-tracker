"""The plan file format, and loading or saving a plan in the database."""

from datetime import date
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator
from sqlmodel import Session, delete, select

from app.models import Milestone, Phase, Plan


class MilestoneIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    done: bool = False


class StageIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    start_date: date
    end_date: date
    milestones: list[MilestoneIn] = []

    @field_validator("milestones", mode="before")
    @classmethod
    def allow_plain_strings(cls, value: Any) -> Any:
        """Accept ["Do X"] as well as [{"title": "Do X"}]."""
        if isinstance(value, list):
            return [{"title": v} if isinstance(v, str) else v for v in value]
        return value

    @model_validator(mode="after")
    def check_dates(self) -> "StageIn":
        if self.end_date < self.start_date:
            raise ValueError(f"stage '{self.title}' ends before it starts")
        return self


class PlanIn(BaseModel):
    title: str = Field(default="My learning plan", min_length=1, max_length=120)
    goal: str = Field(default="", max_length=2000)
    stages: list[StageIn] = []


def get_plan(session: Session) -> Plan | None:
    return session.exec(select(Plan)).first()


def get_phases(session: Session) -> list[Phase]:
    return list(session.exec(select(Phase).order_by(Phase.start_date, Phase.id)).all())


def clear_plan(session: Session, commit: bool = True) -> None:
    session.exec(delete(Milestone))
    session.exec(delete(Phase))
    session.exec(delete(Plan))
    if commit:
        session.commit()


def import_plan(session: Session, data: PlanIn) -> None:
    """Replace the current plan with this one, all or nothing (one commit at the end)."""
    clear_plan(session, commit=False)
    session.add(Plan(title=data.title, goal=data.goal))
    for stage in data.stages:
        phase = Phase(title=stage.title, start_date=stage.start_date, end_date=stage.end_date)
        phase.milestones = [Milestone(title=m.title, done=m.done) for m in stage.milestones]
        session.add(phase)
    session.commit()


def export_plan(session: Session) -> PlanIn:
    plan = get_plan(session) or Plan()
    return PlanIn(
        title=plan.title,
        goal=plan.goal,
        stages=[
            StageIn(
                title=p.title,
                start_date=p.start_date,
                end_date=p.end_date,
                milestones=[MilestoneIn(title=m.title, done=m.done) for m in p.milestones],
            )
            for p in get_phases(session)
        ],
    )
