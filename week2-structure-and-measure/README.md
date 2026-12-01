# Week 2 — Structure it & measure it

Model: `claude-haiku-5-5` · Session 2 · Saturday 5 December 2026, 10:00–13:00

On Saturday the model stops writing paragraphs and starts **filling in forms** (structured outputs, checked by Pydantic), and you **count how often it's right** (your first eval). You also start the six-week project, *The Undocumented Handover*, and commit the score that every later week has to beat.

## Before Saturday
1. **Get this folder:** `git pull --no-rebase --no-edit upstream main` (haven't done the Week 1 hand-in steps yet? leave out `upstream main`).
2. **Bridge 1:** open `exercises/bridge1.html`. An answer key, a mark sheet, a form that checks itself and a test, using `bridge1_python.py`. You run, read and change a word; you don't write code. No key needed. About 40 minutes.
3. **Never programmed before?** Week 1's Bridge 0 is enough for Bridge 1. *Python from zero* lessons 8–12 (Week 1 folder) help if you want to look inside the code.
4. **Week 1 checkpoint** is due **Fri 4 Dec, 8 pm** (Week 1's `exercises/handin.html`).

The labs, the setup check and their step-by-step pages arrive in this folder on **Thursday 3 December**.

## Run Bridge 1
```
uv run bridge1_python.py
uv run pytest tests/test_bridge1.py
```
The first run installs this week's packages (`pydantic`, `pytest`, `ipykernel`), so it takes a minute. No uv? `python -m venv .venv`, activate it, `pip install -r requirements.txt`, then `python bridge1_python.py` and `python -m pytest`.

## Step-by-step pages
Open `exercises/index.html` in your browser.
