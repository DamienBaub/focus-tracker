from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from app.db import init_db
from app.routers import assistant, focus, pages, plan, tasks, wellbeing


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AI Engineer Focus Tracker", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.middleware("http")
async def block_cross_site(request: Request, call_next):
    """Refuse changes (POST, DELETE...) sent by other websites."""
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        site = request.headers.get("sec-fetch-site")
        origin = request.headers.get("origin")
        own_origin = f"{request.url.scheme}://{request.url.netloc}"
        if site not in (None, "same-origin", "none") or (origin and origin != own_origin):
            return PlainTextResponse("Blocked: request from another website", status_code=403)
    return await call_next(request)


app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
for router in (assistant, focus, pages, plan, tasks, wellbeing):
    app.include_router(router.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
