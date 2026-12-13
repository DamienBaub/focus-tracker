from fastapi import FastAPI

from app.config import settings

app = FastAPI(title="AI Engineer Focus Tracker")


@app.get("/health")
def health():
    return {"status": "ok", "user": settings.user_name}
