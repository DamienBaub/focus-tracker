from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.db import init_db
from app.routers import assistant, focus, pages, plan, tasks, wellbeing


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AI Engineer Focus Tracker", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
for router in (assistant, focus, pages, plan, tasks, wellbeing):
    app.include_router(router.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
