from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlmodel import Session

from app.db import get_session
from app.services import assistant
from app.services.dashboard import build_context, context_for_ai
from app.templating import templates

router = APIRouter(prefix="/assistant")


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@router.post("/chat")
def chat(body: ChatIn, session: Session = Depends(get_session)):
    context = context_for_ai(build_context(session))
    return StreamingResponse(
        assistant.stream_reply(body.message, context), media_type="text/plain; charset=utf-8"
    )


@router.get("/status")
async def status(request: Request):
    online = await assistant.is_online()
    return templates.TemplateResponse(request, "partials/ai_status.html", {"online": online})
