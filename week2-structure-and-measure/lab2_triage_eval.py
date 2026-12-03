"""Lab 2: mark the model's work against an answer key.      Run it:   uv run lab2_triage_eval.py

20 tickets a person has already labelled, one call each: about a minute, about a cent.
"""
import evalkit
import triage

MODEL = "claude-haiku-5-5"     # EXTEND: "claude-sonnet-5-5" costs 20 times as much. Is it 20 times better?
RUNS = 1                       # EXTEND: 3, to see whether the score wobbles

# %% 1 · the answer key: 20 tickets, each labelled by a person (the rules are in data/LABELS.md)
answer_key = evalkit.load_jsonl("data/triage_set.jsonl")

# %% 2 · RUN: the model sits the exam.   PREDICT first: how many of 20 will it get fully right?
runs = evalkit.run_triage_eval(answer_key, triage.triage, MODEL, RUNS)

# %% 3 · READ the mark sheet. The wrong ones are the useful ones.
evalkit.mark_sheet(answer_key, runs, triage.version(), MODEL)

# %% 4 · SAVE it, next to your other runs, so you can compare
evalkit.save_triage(runs, triage.version(), MODEL)
# CHANGE ME (Lab 2): now improve prompts/triage_ticket.md (its CHANGE ME line says how) and run this file again.
