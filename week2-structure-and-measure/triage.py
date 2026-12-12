"""ENGINE ROOM: the triage app. You don't need it to run the labs;
the page "How the code works" explains the parts that matter. The form you change is in
ticket_form.py.

(Coders: the part to read is fill_form. Every reply passes two gates before your code uses it:
   gate 1 · shape: the API makes the reply fit the form (the right boxes, only the allowed words);
   gate 2 · rules: Pydantic, the clerk, checks what a form can't hold, such as "10 words or fewer".
 Whether the answer is RIGHT is a third question, and only an eval can answer it (Lab 2).
 The SDK's client.messages.parse() does gates 1 and 2 in one call; they're spelled out here so you can see each.)

Run it:   uv run triage.py                                   draws the blank form (free: no call)
          uv run triage.py "Export button throws a 500"      fills it in for one ticket
"""
import sys
from pathlib import Path

from anthropic import transform_schema
from pydantic import ValidationError, field_validator

from common import MODEL, client, load_prompt, prompt_version, text_of, usage_of
from ticket_form import MAX_SUMMARY_WORDS, TicketForm

PROMPT_FILE = Path(__file__).resolve().parent / "prompts" / "triage_ticket.md"


class Ticket(TicketForm):
    """The form from ticket_form.py, plus the two rules a form can't hold."""

    @field_validator("priority", "category", mode="before")
    @classmethod
    def lowercase(cls, value):
        """The API can send "High" for "high" (its docs say the case of a word isn't guaranteed)."""
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator("summary")
    @classmethod
    def short_summary(cls, value):
        """The form can't count words, so your code does."""
        words = len(value.split())
        if words > MAX_SUMMARY_WORDS:
            raise ValueError(f"summary has {words} words; the rule is {MAX_SUMMARY_WORDS} or fewer")
        return value


def form() -> dict:
    """The JSON schema the API receives: the Ticket class, turned into a form the API can enforce."""
    return transform_schema(Ticket)


def fill_form(messages: list, model: str = MODEL) -> dict:
    """One call. Returns {"ticket": a Ticket or None, "error": why not, "raw": the reply text, "usage": the receipt}."""
    message = client.messages.create(
        model=model,
        max_tokens=1024,                                   # a ceiling for thinking + the form together
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": form()}},   # gate 1
        messages=messages,
    )
    result = {"ticket": None, "error": None, "raw": text_of(message), "usage": usage_of(message, model)}
    if message.stop_reason != "end_turn":                  # "refusal" or "max_tokens": the form may be half filled
        result["error"] = f"the reply stopped early: {message.stop_reason}"
        return result
    try:
        result["ticket"] = Ticket.model_validate_json(result["raw"])                         # gate 2
    except ValidationError as err:
        result["error"] = str(err)
    return result


def triage(ticket_text: str, model: str = MODEL) -> dict:
    """Triage one ticket with the prompt in prompts/triage_ticket.md."""
    prompt = load_prompt(PROMPT_FILE, ticket=ticket_text)
    return fill_form([{"role": "user", "content": prompt}], model)


def version() -> str:
    """The version line of the prompt file, e.g. "v1"."""
    return prompt_version(PROMPT_FILE)


# --------------------------------------------------------------------------- printing for people
def short_reason(error: str) -> str:
    """The one useful line of an error, e.g. "summary has 12 words; the rule is 10 or fewer"."""
    for line in error.splitlines():
        if "[type=" in line:
            return line.split("[type=")[0].strip().removeprefix("Value error, ")
    return error.splitlines()[0]


def _boxes(box: dict, chosen=None) -> str:
    if "enum" in box:
        return "  ".join(f"[{'x' if word == chosen else ' '}] {word}" for word in box["enum"])
    if box.get("type") == "boolean":
        return f"[{'x' if chosen is True else ' '}] yes  [{'x' if chosen is False else ' '}] no"
    return "______________________" if chosen is None else str(chosen)


def show_form() -> None:
    """Draw the blank form, the way you'd see it on paper."""
    for name, box in form()["properties"].items():
        hint = box.get("description", "")
        print(f"  {name:<13}{_boxes(box)}" + (f"   ({hint})" if hint else ""))


def show(result: dict) -> None:
    """Draw one filled-in form and what it cost, or say why there isn't one."""
    if result["ticket"] is None:
        print("  REFUSED by the clerk:", short_reason(result["error"]))
    else:
        for name, box in form()["properties"].items():
            print(f"  {name:<13}{_boxes(box, getattr(result['ticket'], name))}")
    print(f"  (cost of this call: ${result['usage']['cost_usd']:.6f})")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        show_form()
    else:
        show(triage(sys.argv[1]))
