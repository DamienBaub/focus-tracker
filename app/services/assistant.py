from collections.abc import AsyncIterator

from openai import APIConnectionError, APIStatusError, AsyncOpenAI

from app.config import settings

client = AsyncOpenAI(base_url=settings.llm_base_url, api_key=settings.llm_api_key)

SYSTEM_PROMPT = """You are a concise, encouraging study coach for {name}.
Base your advice on their plan and progress below. Give short, practical answers.
Prefer a next step that fits in one 25-minute focus session.

Current state:
{context}"""


async def stream_reply(message: str, context: str) -> AsyncIterator[str]:
    """Yield the model's answer piece by piece."""
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT.format(name=settings.user_name, context=context),
        },
        {"role": "user", "content": message},
    ]
    try:
        stream = await client.chat.completions.create(
            model=settings.llm_model, messages=messages, stream=True
        )
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    except APIConnectionError:
        yield "Local AI is offline. Start your model server and try again."
    except APIStatusError as error:
        yield f"The model server returned an error ({error.status_code}). Check LLM_MODEL in .env."


async def is_online() -> bool:
    try:
        await client.with_options(timeout=2.0).models.list()
        return True
    except Exception:
        return False
