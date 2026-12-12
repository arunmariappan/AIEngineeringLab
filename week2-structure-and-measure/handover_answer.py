"""ENGINE ROOM: the project app, Week 2 version. You don't need it to run the labs;
the page "How the code works" explains the marking of its answers. Its prompt is in
prompts/handover_answer.md. It answers one question about BillBandi (The Undocumented Handover).

This week the model gets NO documents. It's "closed book", and its score is the baseline: what the
model knows about your team on its own. Week 3 gives it the documents through search, behind the
same answer() function, and the same 30 questions measure the difference.

Run it:   uv run handover_answer.py "Which port does reports-service listen on?"
"""
import json
import sys
from pathlib import Path
from typing import Literal

from anthropic import transform_schema
from pydantic import BaseModel, Field, ValidationError, field_validator

from common import MODEL, client, load_prompt, prompt_version, text_of, usage_of

PROMPT_FILE = Path(__file__).resolve().parent / "prompts" / "handover_answer.md"
QUESTIONS_FILE = Path(__file__).resolve().parent.parent / "handover" / "questions.jsonl"   # the project folder, next to this one


class Answer(BaseModel):
    """The form for every answer. "not_in_docs" is an allowed, honest answer."""
    status: Literal["answered", "not_in_docs"]
    answer: str = Field(description="The answer in one or two sentences; empty if status is not_in_docs")

    @field_validator("status", mode="before")
    @classmethod
    def lowercase(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


def answer(question: str, model: str = MODEL) -> dict:
    """One question in. Returns {"answer": an Answer or None, "error": why not, "raw": the reply, "usage": the receipt}."""
    message = client.messages.create(
        model=model,
        max_tokens=1024,
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": transform_schema(Answer)}},
        messages=[{"role": "user", "content": load_prompt(PROMPT_FILE, question=question)}],
    )
    result = {"answer": None, "error": None, "raw": text_of(message), "usage": usage_of(message, model)}
    if message.stop_reason != "end_turn":
        result["error"] = f"the reply stopped early: {message.stop_reason}"
        return result
    try:
        result["answer"] = Answer.model_validate_json(result["raw"])
    except ValidationError as err:
        result["error"] = str(err)
    return result


def version() -> str:
    """The version line of the prompt file, e.g. "v1"."""
    return prompt_version(PROMPT_FILE)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit('Usage: uv run handover_answer.py "your question about BillBandi"')
    result = answer(sys.argv[1])
    print(json.dumps(result["answer"].model_dump() if result["answer"] else {"error": result["error"]}, indent=2))
    print(f"cost: ${result['usage']['cost_usd']:.6f}")
