"""LOOK INSIDE the form and the marking: one ticket, one step at a time, with every value printed.

Run it all:             uv run look_inside.py
Or one step at a time:  open this file in VS Code and press Run Cell above each "# %%" line, from the top.

The page that explains the code behind each step, line by line: exercises/how-the-code-works.html
Steps 1 to 4 are free and need no key. Step 5 is one call, about $0.0001.
"""
import json

from pydantic import ValidationError

import evalkit
import triage

answer_key = evalkit.load_jsonl("data/triage_set.jsonl")
case = answer_key[1]            # CHANGE ME: 0 to 19, one for each ticket in the answer key

# %% 1 · THE TICKET, and what a person said about it
print("1 · THE TICKET")
print(f"  {case['id']}: {case['text']}")
print(f"  the person's answer: {case['priority']} / {case['category']}")

# %% 2 · THE BLANK FORM: the class in ticket_form.py, drawn
print("\n2 · THE BLANK FORM")
triage.show_form()

# %% 3 · THE FORM, AS IT'S SENT: one box, in the shape the API reads
print("\n3 · THE FORM, AS IT'S SENT (the priority box)")
print(" ", json.dumps(triage.form()["properties"]["priority"]))

# %% 4 · THE CLERK SAYS NO: a form with a summary that's too long (we wrote this one; no call)
too_long = {"priority": "high", "category": "billing", "evidence": "charged twice", "needs_human": True,
            "summary": "The customer says the card was charged two times for the same November subscription"}
print("\n4 · THE CLERK SAYS NO")
try:
    triage.Ticket.model_validate_json(json.dumps(too_long))
except ValidationError as error:
    print("  refused:", triage.short_reason(str(error)))

# %% 5 · ONE CALL: the model fills in the form, and this is the text it sends back
result = triage.triage(case["text"])
print("\n5 · THE REPLY, as plain text")
print(" ", result["raw"])

# %% 6 · THE CHECKED FORM: the same reply, now an object with boxes
ticket = result["ticket"]
print("\n6 · THE CHECKED FORM")
if ticket is None:
    raise SystemExit(f"  the clerk refused it: {triage.short_reason(result['error'])}. Run it again.")
print(f"  ticket.priority = {ticket.priority}")
print(f"  ticket.summary  = {ticket.summary}")

# %% 7 · THE MARK: the model's ticks next to the person's
print("\n7 · THE MARK")
print(f"  the person: {case['priority']} / {case['category']}   the model: {ticket.priority} / {ticket.category}")
print(f"  {evalkit.grade_triage(case, ticket)}")
