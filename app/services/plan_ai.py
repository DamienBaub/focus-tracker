"""Turn a plan written for humans (.docx, .md, .txt) into a PlanIn, using the local model."""

import re
from io import BytesIO

from docx import Document
from docx.table import Table
from pydantic import ValidationError

from app.config import settings
from app.services.assistant import client
from app.services.plan_io import PlanIn

PROMPT = """You convert learning plans into JSON. Reply with JSON only, in exactly this shape:
{"title": "short plan name", "goal": "one or two sentences",
 "stages": [{"title": "...", "start_date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD",
             "milestones": ["short, concrete deliverable", "..."]}]}
Rules: one stage per phase or time period in the plan, in date order. Use only what the
document says; do not invent milestones. If a date has only a month, use the first or last
day of that month."""


def extract_text(filename: str, data: bytes) -> str:
    """Plain text from an uploaded file. Word tables are kept as 'cell | cell' lines."""
    if filename.lower().endswith(".docx"):
        lines = []
        document = Document(BytesIO(data))
        for block in document.iter_inner_content():  # paragraphs and tables, in order
            if isinstance(block, Table):
                lines += [" | ".join(cell.text for cell in row.cells) for row in block.rows]
            else:
                lines.append(block.text)
        return "\n".join(line for line in lines if line.strip())
    return data.decode("utf-8", errors="replace")


def parse_plan_json(answer: str) -> PlanIn:
    answer = re.sub(r"<think>.*?</think>", "", answer, flags=re.S)  # drop reasoning, if any
    match = re.search(r"\{.*\}", answer, flags=re.S)
    if not match:
        raise ValueError("the model did not return any JSON")
    return PlanIn.model_validate_json(match.group(0))


async def plan_from_text(text: str, attempts: int = 2) -> PlanIn:
    """Ask the model for JSON, validate it with Pydantic, and give it one chance to fix errors."""
    messages = [
        {"role": "system", "content": PROMPT},
        {"role": "user", "content": text[:60_000]},
    ]
    error: Exception | None = None
    for _ in range(attempts):
        response = await client.with_options(timeout=120).chat.completions.create(
            model=settings.llm_model, messages=messages, temperature=0
        )
        answer = response.choices[0].message.content or ""
        try:
            return parse_plan_json(answer)
        except (ValueError, ValidationError) as exc:
            error = exc
            messages += [
                {"role": "assistant", "content": answer},
                {
                    "role": "user",
                    "content": f"That was not valid: {exc}. Reply with fixed JSON only.",
                },
            ]
    raise ValueError(f"could not read a plan from that document ({error})")
