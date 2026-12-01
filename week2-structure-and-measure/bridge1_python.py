"""Bridge 1: the ideas Week 2 needs. No API key needed; nothing leaves your laptop.

Run it:    uv run bridge1_python.py
(Optional, for coders: click "Run Cell" above each "# %%" line in VS Code. Bridge 1 page, step 6.)

The story: a pretend model sorted six support tickets into categories. A person sorted the same six by
hand: that's the ANSWER KEY. How often did the model agree? On Saturday you ask that question of a real
model, with real tickets. Here you answer it for six pretend ones.

You run this file, read what it prints, and change one word. The code that does the work is in
bridge1_scoring.py; looking inside it is optional.
"""
# %% 1 · The answer key: one dict per ticket
from pathlib import Path

from pydantic import ValidationError

from bridge1_scoring import Ticket, is_correct, load_cases, save_report, score

cases = load_cases(Path("data/bridge1_cases.jsonl"))
print(len(cases), "tickets. The first one, as a Python dict:")
print(cases[0])
print("The answer key says:", cases[0]["expected"])
print("The model said:     ", cases[0]["got"])

# %% 2 · Mark each one: right or WRONG
print("\nMARK SHEET")
for case in cases:
    if is_correct(case["expected"], case["got"]):
        mark = "right"
    else:
        mark = "WRONG"
    print(f"{case['id']}. {mark}: the key says {case['expected']}, the model said {case['got']}  ({case['ticket']})")

# %% 3 · Count: that's the score
report = score(cases)
print(f"SCORE: {report['right']} right out of {report['total']} ({report['percent']}%)")
print("Mix-ups (answer key -> model):", report["mistakes"])

# %% 4 · Save it, so next time you can compare
save_report(report)

# %% 5 · A form that checks itself
first = Ticket.model_validate({"category": "bug", "summary": "Export button throws a 500"})
print("\nFORM 1 passed the checks:", first.category, "|", first.summary)

# CHANGE ME (Bridge 1, step 4): read the error this prints, then fix "biling" and run again.
second = {"category": "biling", "summary": "Charged twice for November"}
try:                                      # try to fill in the form...
    ticket = Ticket.model_validate(second)
    print("FORM 2 passed the checks:", ticket.category, "|", ticket.summary)
except ValidationError as error:          # ...and if it's refused, say why instead of stopping
    print("\nFORM 2 was refused. Read it from the top:")
    print(error)

# %% 6 · assert: one line that says "this must be true"
assert is_correct("Bug", "bug")           # it's true, so nothing happens and the program carries on
print("\nThe assert passed without a word. Next:  uv run pytest tests/test_bridge1.py")
