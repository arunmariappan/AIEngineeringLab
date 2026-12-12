# Week 2 — Structure it & measure it

Model: `claude-haiku-5-5` · Session 2 · Saturday 5 December 2026, 10:00–13:00

**In plain words: make it fill in a form, check the form, keep score.** Last week the model wrote you letters. This week you hand it a form (structured outputs, checked by Pydantic), you mark its work against an answer key (your first eval), and you sit the six-week project's first exam, closed book.

## Before Saturday
1. **Get this folder:** `git pull --no-rebase --no-edit upstream main` (haven't done the Week 1 hand-in steps yet? leave out `upstream main`).
2. **Bridge 1:** `exercises/bridge1.html`. About 40 minutes, no key needed, no code to write.
3. **Setup check:** `exercises/setup.html`. Copy your `.env` across from the Week 1 folder, then `uv run week2_check.py`.
4. **Want the whole week with no code?** `exercises/forms-checks-marks.html`.
5. **Week 1 checkpoint** is due **Fri 4 Dec, 8 pm**.

## On Saturday
| Lab | Run | You change |
|---|---|---|
| 1 · The model fills in a form | `uv run triage.py` (the blank form, free), then `uv run lab1_structured_triage.py` | one ticket of your own; one character in `ticket_form.py` (delete the `#` on the last line); one line of English in `prompts/triage_ticket.md` |
| 2 · Mark the model's work | `uv run lab2_triage_eval.py` | the instructions in `prompts/triage_ticket.md` (v2); the blanks in `EVAL-NOTES.md` |
| 3 · Your baseline | `uv run lab3_handover_baseline.py` | the instructions in `prompts/handover_answer.md` (v2); `False` to `True` on one line |

Tests, with no key and no cost: `uv run pytest`. It says `17 passed, 1 skipped` before Lab 1's change and `18 passed` after it.

## Which files do I open?
- **You open these:** `ticket_form.py`, the three `lab….py` files, `prompts/`, `data/LABELS.md`, `EVAL-NOTES.md`, `specs/handover_spec.md`.
- **READ THE CODE:** `uv run look_inside.py` prints every step of one ticket, from form to mark; the page *How the code works* explains the Python line by line.
- **ENGINE ROOM (can stay closed):** `triage.py`, `evalkit.py`, `handover_answer.py`, `common.py`, `bridge1_scoring.py`.
- **For coders:** `demo_retry.py`, `stretch_llm_judge.py`, `tests/`.

## Step by step
Open `exercises/index.html` in your browser: the run-sheet, a page for every lab, and your checkpoint (due **Fri 11 Dec, 8 pm**).

No uv? `python -m venv .venv`, activate it, `pip install -r requirements.txt`, then `python` instead of `uv run`.
