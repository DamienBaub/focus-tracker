from datetime import date, datetime

from sqlmodel import Field, Relationship, SQLModel


class Plan(SQLModel, table=True):
    """One row: the name and goal of whatever plan you load."""

    id: int | None = Field(default=None, primary_key=True)
    title: str = "My learning plan"
    goal: str = ""


class Phase(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    start_date: date
    end_date: date
    milestones: list["Milestone"] = Relationship(
        back_populates="phase",
        cascade_delete=True,  # deleting a stage deletes its milestones
        sa_relationship_kwargs={"order_by": "Milestone.id"},
    )

    @property
    def progress(self) -> int:
        if not self.milestones:
            return 0
        done = sum(1 for m in self.milestones if m.done)
        return round(100 * done / len(self.milestones))


class Milestone(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    phase_id: int = Field(foreign_key="phase.id", ondelete="CASCADE")
    title: str
    done: bool = False
    phase: Phase | None = Relationship(back_populates="milestones")


class FocusSession(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    day: date = Field(index=True)
    finished_at: datetime
    minutes: int


class Task(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    day: date = Field(index=True)
    title: str
    est_minutes: int = 30
    done: bool = False


class Wellbeing(SQLModel, table=True):
    day: date = Field(primary_key=True)
    mood: int | None = None
    energy: int | None = None
    hydrated: bool = False
    walked: bool = False
