"""A form that breaks a rule goes back with a note.      Run it:   uv run demo_retry.py      (2 or 3 calls)

Arun runs this live in Topic 2. The rule is silly on purpose (4 words or fewer), so the first try usually fails.
(Coders, Lab 1's EXTEND: read triage_with_retry. It sends the model's own form back with the clerk's note, at most
twice, and then a person takes over. Try another rule, or another ticket.)
"""
import json

import triage

TICKET = "Printer and scanner both stopped at 7 pm. I have a queue of customers and I can't print a single bill!!"
RULE = 4            # words allowed in the summary (the real rule is 10)
# The prompt and the form still say 10 words, so the note must say which rule wins. Without this line, in our test the
# model sent the same form back three times; with it, any of three endings: fixed on try 2, on try 3, or a person.
FIX_IT = ("This rule wins over anything the form or the instructions said. "
          "Fix that box, keep the others as they were, and send the whole form again.")


def triage_with_retry(ticket_text: str, tries: int = 3) -> dict:
    messages = [{"role": "user", "content": triage.load_prompt(triage.PROMPT_FILE, ticket=ticket_text)}]
    result = {}
    for attempt in range(1, tries + 1):
        result = triage.fill_form(messages)
        if not result["raw"]:
            break                                              # nothing came back to correct
        try:
            summary = json.loads(result["raw"]).get("summary", "")
        except json.JSONDecodeError:
            summary = "(half a form)"
        print(f"THE MODEL, try {attempt}:   summary: {summary}")
        if result["ticket"] is not None:
            print("THE CLERK:          accepted\n")
            return result
        note = triage.short_reason(result["error"])
        print(f"THE CLERK:          sent back with a note: {note}\n")
        messages += [
            {"role": "assistant", "content": result["raw"]},
            {"role": "user", "content": f"That form broke a rule:\n{note}\n{FIX_IT}"},
        ]
    print("Still not right after the retries: a person takes over.")
    return result


if __name__ == "__main__":
    print("TICKET:", TICKET, f"\nRULE:   the summary may have {RULE} words or fewer\n")
    triage.MAX_SUMMARY_WORDS = RULE
    triage_with_retry(TICKET)
