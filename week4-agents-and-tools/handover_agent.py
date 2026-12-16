"""ENGINE ROOM: your agent, sitting the exam. You don't need it to run the labs.

It calls the run_agent you finished, with one addition: the final answer must fit a form, so code can mark it. It's the
same form as last week: a tick box, the answer, and the pages it came from.

Try it:   uv run handover_agent.py "Which port does reports-service listen on?"
"""
import re
import sys
from pathlib import Path
from typing import Literal

from anthropic import transform_schema
from pydantic import BaseModel, Field, ValidationError, field_validator

import tools
from agent import run_agent
from common import MODEL, load_prompt

PROMPT_FILE = Path(__file__).resolve().parent / "prompts" / "agent.md"


class Answer(BaseModel):
    """The form for every answer. "not_in_docs" is an allowed, honest answer."""
    status: Literal["answered", "not_in_docs"] = Field(
        description="answered only if the pages state the exact fact asked for; otherwise not_in_docs")
    answer: str = Field(description="The answer in one or two sentences; empty if status is not_in_docs")
    sources: list[str] = Field(description="The file names of the pages the answer comes from; empty if not_in_docs")

    @field_validator("status", mode="before")
    @classmethod
    def lowercase(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


def what_it_did(messages: list) -> tuple[list[str], list[str]]:
    """Read the conversation: what it searched for, and which pages came back (each once, in order)."""
    searches, pages = [], []
    for message in messages[1:]:
        for block in message["content"]:
            if isinstance(block, dict) and block.get("type") == "tool_result":
                pages += re.findall(r'<page source="([^"]+)"', block["content"])
            elif getattr(block, "type", "") == "tool_use":
                searches.append(str(block.input.get("query", block.input)))
    return searches, list(dict.fromkeys(pages))


def answer(question: str, model: str = MODEL, max_steps: int = 6, max_cost: float = 0.01, first_step: str = "auto",
           show=lambda line: None) -> dict:
    """One question in. Returns {"answer": an Answer or None, "error": why not, "steps", "searches", "pages", "cost",
    "stopped"}."""
    form = {"type": "json_schema", "schema": transform_schema(Answer)}
    result = run_agent(question, load_prompt(PROMPT_FILE), [tools.SEARCH_DOCS], tools.run_tool, max_steps, max_cost,
                       first_step, form=form, model=model, show=show)
    searches, pages = what_it_did(result["messages"])
    row = {"answer": None, "error": None, "raw": result["answer"], "steps": result["steps"], "searches": searches,
           "pages": pages, "cost": round(result["cost"], 6), "stopped": result["stopped"]}
    if result["stopped"]:
        row["error"] = f"stopped at {result['stopped']}"
        return row
    try:
        row["answer"] = Answer.model_validate_json(result["answer"])
    except ValidationError as err:
        row["error"] = str(err)
    return row


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit('Usage: uv run handover_agent.py "your question about BillBandi"')
    row = answer(sys.argv[1], show=print)
    print("answer:", row["answer"] or row["error"])
    print(f"{row['steps']} steps · ${row['cost']:.5f}")
