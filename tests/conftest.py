import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import get_session
from app.main import app
from app.services.plan_io import PlanIn, import_plan

EXAMPLE_PLAN = {
    "title": "Test plan",
    "goal": "Learn things",
    "stages": [
        {
            "title": "Stage A",
            "start_date": "2027-01-01",
            "end_date": "2027-01-31",
            "milestones": ["One", "Two", "Three", "Four"],
        },
        {"title": "Stage B", "start_date": "2027-02-01", "end_date": "2027-02-28"},
    ],
}


@pytest.fixture
def session():
    # A fresh in-memory database for every test, so tests never touch focus.db.
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app, base_url="http://127.0.0.1")
    app.dependency_overrides.clear()


@pytest.fixture
def with_plan(session):
    import_plan(session, PlanIn.model_validate(EXAMPLE_PLAN))
    return session
