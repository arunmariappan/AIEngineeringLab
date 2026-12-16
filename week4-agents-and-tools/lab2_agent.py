"""Lab 2: finish the agent, then measure it.      Run it:   uv run lab2_agent.py      (under a minute, about 1.5 cents)

First finish agent.py (three lines). Then: one hard question, and the same 30 questions as last week.
"""
import check_agent
import evalkit
import tools
from agent import run_agent
from common import load_prompt

MODEL = "claude-haiku-5-5"
MAX_STEPS = 6           # the most times the agent may go round, for one question
MAX_COST = 0.01         # ...and the most it may spend on one question, in dollars
FIRST_STEP = "auto"     # CHANGE ME (Lab 2, step 6): "any" = on the first round it MUST ask for a tool

# %% 1 · IS agent.py FINISHED? (Free: a stand-in plays the model. It stops here if a line is missing.)
check_agent.ready()
evalkit.check_version("lab2")      # a changed prompt needs a new version line, or the run stops here

# %% 2 · ONE HARD QUESTION. Last week every search brought back only half of this answer.   PREDICT: how many searches?
question = "Shops say their UPI payments are missing after month-end. Where do you look first, and who owns the fix?"
print("\nQUESTION:", question)
result = run_agent(question, load_prompt("prompts/agent.md"), [tools.SEARCH_DOCS], tools.run_tool, MAX_STEPS, MAX_COST,
                   FIRST_STEP)
print("ANSWER:", result["answer"] or result["stopped"])
print(f"  {result['steps']} steps · ${result['cost']:.5f}")

# %% 3 · THE EXAM: last week's 30 questions.   PREDICT: a higher score? What will a run cost? (Last week: under a cent.)
questions = evalkit.load_jsonl(evalkit.QUESTIONS_FILE)
rows = evalkit.run_exam(questions, MODEL, MAX_STEPS, MAX_COST, FIRST_STEP)

# %% 4 · READ the score card: the agent next to last week's search-then-answer
evalkit.score_card(questions, rows, MODEL)

# %% 5 · SAVE it in results/ (commit it: checkpoint item 3)
evalkit.save_exam(rows, MODEL, MAX_STEPS, MAX_COST, FIRST_STEP)
# CHANGE ME (Lab 2, step 5): now add one rule to prompts/agent.md (its CHANGE ME line says which), and run this again.
