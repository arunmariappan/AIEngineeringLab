"""Lab 3: your baseline on The Undocumented Handover.      Run it:   uv run lab3_handover_baseline.py

30 questions about BillBandi, and the model gets NO documents: a closed-book exam. About 90 seconds, about a cent.
Every later week sits the same 30 questions. This is the score to beat.
"""
import evalkit
import handover_answer

MODEL = "claude-haiku-5-5"
SAVE_AS_BASELINE = False       # CHANGE ME (Lab 3): True, for the run you want to commit as your baseline

# %% 1 · the exam paper: the team's documents answer 22 of the 30 questions; nobody can answer the other 8
questions = evalkit.load_jsonl(handover_answer.QUESTIONS_FILE)

# %% 2 · RUN: closed book.   PREDICT first: with no documents, what's the best score an honest model could get?
rows = evalkit.run_handover(questions, handover_answer.answer, MODEL)

# %% 3 · READ the score card, and the made-up answers next to what the documents really say
evalkit.score_card(questions, rows, handover_answer.version(), MODEL)

# %% 4 · SAVE it, next to your other runs (and, when you're ready, as your baseline)
evalkit.save_handover(rows, handover_answer.version(), MODEL, SAVE_AS_BASELINE)
# CHANGE ME (Lab 3): now improve prompts/handover_answer.md (its CHANGE ME line says how) and run this file again.
