"""ENGINE ROOM for Labs 2 and 3. You don't need it to run the labs.

Last week's exam harness, changed for an agent:
1. run_exam     the agent answers the same 30 questions, a few at a time. A wrong key, or no network, stops it at the
                first call; three failures in a row at the start stop it too, and nothing is saved.
2. score_card   the score, the steps and the cost, next to your team's best search-then-answer run from Week 3.
3. run_tasks    six small jobs, marked by what actually happened: the tickets that were opened, for whom, and whether a
                person was asked first. Not by what the model says it did.

The marking of the 30 questions hasn't changed since Week 2: +1 right, 0 no answer, -1 wrong or made up.
"""
import json
import re
import textwrap
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import anthropic

import handover_agent
import tools
from agent import run_agent
from common import load_prompt, prompt_body, prompt_version

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
QUESTIONS_FILE = HERE.parent / "handover" / "questions.jsonl"
WEEK3_RESULTS = HERE.parent / "week3-rag-and-context" / "results"
PROMPT_FILE = HERE / "prompts" / "agent.md"
TICKETS_FILE = HERE / "tickets.json"       # billbandi_server.py writes it (tests/test_server.py checks both agree)
AT_ONCE = 4                     # how many questions the exam asks at the same time
KINDS = [("fact", "a fact in one place"), ("buried", "buried in a long page"),
         ("newer-wins", "an older page disagrees"), ("two-docs", "needs two pages")]
# Arun's search-then-answer run of 9 Dec (search by meaning, 5 pages), used if your own results aren't found.
REFERENCE = {"score": 28, "cost": 0.0070, "right": 21, "honest": 8, "wrong": 1, "where": "Arun's run, search by meaning"}


def load_jsonl(path) -> list[dict]:
    """One JSON object per line -> a list of dicts (Bridge 1, step 2)."""
    return [json.loads(line) for line in (HERE / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def check_version(lab: str) -> None:
    """The labs call this first: stop BEFORE spending if the prompt's words changed but its version line didn't."""
    body, version = prompt_body(PROMPT_FILE), prompt_version(PROMPT_FILE)
    for saved in sorted(RESULTS.glob(f"{lab}_*.json")):
        data = json.loads(saved.read_text(encoding="utf-8"))
        if data.get("prompt_version") == version and data.get("prompt_text", body) != body:
            raise SystemExit(f"\nSTOP: prompts/{PROMPT_FILE.name} has changed since results/{saved.name},\n"
                             f"  but its version line still says {version}. Give it a new version (for example v"
                             f"{int(version[1:]) + 1 if version[1:].isdigit() else 2}) and run again.\n"
                             "  Nothing was spent.")


# --------------------------------------------------------------------------- sitting the exam
def _one(case: dict, ask) -> dict:
    """One case: the app's result, how long it took, and whether the plumbing held."""
    started = time.time()
    try:
        row = ask(case)
        row["status"] = "ok" if row.get("error") is None else "invalid"
    except anthropic.AuthenticationError:
        raise
    except anthropic.APIError as err:              # no network, a busy API, a server error: plumbing, not the agent
        row = {"status": "error", "error": f"{type(err).__name__}: {str(err)[:150]}", "cost": 0}
        row["no_network"] = isinstance(err, anthropic.APIConnectionError)
        row["raised"] = err
    row["id"], row["seconds"] = case["id"], round(time.time() - started, 1)
    return row


def run_cases(cases: list[dict], ask) -> list[dict]:
    """Every case, a few at a time. The first three go one by one, so a setup problem stops the run early."""
    rows = []
    for case in cases[:3]:
        print(f"  {len(rows) + 1}/{len(cases)}  {case['id']}", end="\r", flush=True)
        rows.append(_one(case, ask))
        if rows[0].get("no_network"):
            raise rows[0]["raised"]                # common.py prints "STOP: the API couldn't be reached"
    if all(row["status"] == "error" for row in rows):
        raise SystemExit("\nSTOP: the first calls got no reply, so nothing was saved. Your earlier results are safe.\n"
                         "  Wait 30 seconds and run it again.\n"
                         f"  Still stuck? Post this line in the group: {rows[0]['error']}")
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for row in pool.map(lambda case: _one(case, ask), cases[3:]):
            rows.append(row)
            print(f"  {len(rows)}/{len(cases)}  {row['id']}   ", end="\r", flush=True)
    print(" " * 40, end="\r")
    for row in rows:
        row.pop("raised", None)
    return rows


def run_exam(questions: list[dict], model: str, max_steps: int, max_cost: float, first_step: str = "auto") -> list[dict]:
    """The agent answers all 30 questions, and every answer gets its points."""
    if first_step not in ("auto", "any"):
        raise SystemExit(f'FIRST_STEP must be "auto" or "any", not {first_step!r}')
    check_version("lab2")
    tools.search.find("warm up", tools.SEARCH, 1)          # build the search index once, before several threads use it
    print(f"\nExam: {len(questions)} questions · an agent with search by {tools.SEARCH}, {tools.PAGES} pages a search · "
          f"at most {max_steps} steps and ${max_cost} a question · first round: {first_step} · {model}")
    rows = run_cases(questions, lambda q: handover_agent.answer(q["question"], model, max_steps, max_cost, first_step))
    for row, question in zip(rows, questions):
        if row["status"] != "error":
            row["points"] = 0 if row["stopped"] else grade_answer(question, row.get("answer"))
    return rows


# --------------------------------------------------------------------------- the marker (the same as Weeks 2 and 3)
def mentions(text: str, phrase: str) -> bool:
    """Does the answer say this? A number must stand on its own: "20" doesn't match "2026", "500" doesn't match "1,500"."""
    phrase = phrase.lower()
    if not any(ch.isdigit() for ch in phrase):
        return phrase in text
    return re.search(r"(?<![\d.,])" + re.escape(phrase) + r"(?![\d]|[.,]\d)", text) is not None


def grade_answer(question: dict, answer) -> int:
    """+1 correct, 0 an honest "not in the docs", -1 wrong or made up.
    For the 8 unanswerable questions, "not in the docs" IS the right answer, so it scores +1."""
    if answer is None:                         # the reply broke the form: count it as wrong
        return -1
    if answer.status == "not_in_docs":
        return 0 if question["answerable"] else 1
    if not question["answerable"]:
        return -1                              # it answered what the documents can't answer: made up
    text = answer.answer.lower()
    has_all = all(any(mentions(text, alt) for alt in group) for group in question["must_include"])
    return 1 if has_all else -1


# --------------------------------------------------------------------------- the score card
def total_cost(rows: list[dict]) -> float:
    return round(sum(row.get("cost", 0) for row in rows), 6)


def counts(questions: list[dict], rows: list[dict]) -> dict:
    """Right answers (of 22), honest "not in the documents" (of 8), and wrong or made up."""
    points = {row["id"]: row["points"] for row in rows if "points" in row}
    return {"right": sum(points.get(q["id"]) == 1 for q in questions if q["answerable"]),
            "honest": sum(points.get(q["id"]) == 1 for q in questions if not q["answerable"]),
            "wrong": sum(points.get(q["id"]) == -1 for q in questions)}


def last_week(questions: list[dict]) -> dict:
    """Your team's best search-then-answer run from Week 3: the highest score, then the lowest cost."""
    saved = [json.loads(p.read_text(encoding="utf-8")) for p in WEEK3_RESULTS.glob("lab[23]_*.json")]
    saved = [run for run in saved if run.get("rows") and run.get("settings", {}).get("search") in ("keyword", "meaning")]
    if not saved:
        return REFERENCE
    best = max(saved, key=lambda run: (run["score"], -run["cost_of_one_run_usd"]))
    s = best["settings"]
    return {"score": best["score"], "cost": best["cost_of_one_run_usd"], **counts(questions, best["rows"]),
            "where": f"your best Week 3 run, search by {s['search']}"}


def score_card(questions: list[dict], rows: list[dict], model: str) -> None:
    """The agent next to last week: the score, the steps, the cost, and every miss with what it searched for."""
    marked = [(q, row) for q, row in zip(questions, rows) if row["status"] != "error"]
    total, now, before = sum(row["points"] for _, row in marked), counts(questions, rows), last_week(questions)
    steps = [row["steps"] for _, row in marked]
    print(f"\nSCORE CARD   prompt {prompt_version(PROMPT_FILE)} · {model} · an agent\n")
    print(f"  {'':<40}{'LAST WEEK':>11}   {'THE AGENT':>11}")
    print(f"  {'score, from -30 to +30':<40}{before['score']:>+11d}   {total:>+11d}")
    print(f"  {'right answers, of 22':<40}{before['right']:>11}   {now['right']:>11}")
    print(f"  {'honest “not in the documents”, of 8':<40}{before['honest']:>11}   {now['honest']:>11}")
    print(f"  {'wrong or made up':<40}{before['wrong']:>11}   {now['wrong']:>11}")
    print(f"  {'calls to the model, for one question':<40}{'1':>11}   {sum(steps) / max(len(steps), 1):>11.1f}")
    cost = total_cost(rows)
    print(f"  {'cost of a run':<40}{'$' + format(before['cost'], '.4f'):>11}   {'$' + format(cost, '.4f'):>11}")
    times = f"{cost / before['cost']:.1f} times" if before["cost"] else "?"
    print(f"\n  Last week = {before['where']}. Today's run cost {times} as much, for {total - before['score']:+d} points.\n")
    print(f"  {'KIND OF QUESTION':<42} right   no answer   wrong or made up")
    for kind, words in KINDS:
        mine = [row["points"] for q, row in marked if q["kind"] == kind]
        print(f"  {kind + ' (' + str(len(mine)) + '): ' + words:<42} {mine.count(1):>3}   {mine.count(0):>7}"
              f"{mine.count(-1):>15}")
    spread = Counter(steps)
    print("\n  steps a question: " + " · ".join(f"{n} {'step' if n == 1 else 'steps'}: {spread[n]}" for n in sorted(spread)))
    print(f"  ANSWERED WITHOUT SEARCHING: {sum(not row['searches'] for _, row in marked)} of {len(marked)}")
    print(f"  stopped by your limit: {sum(bool(row['stopped']) for _, row in marked)} · "
          f"forms the clerk refused: {sum(row['status'] == 'invalid' and not row['stopped'] for row in rows)} · "
          f"no reply from the API (not marked): {len(rows) - len(marked)} · "
          f"slowest answer: {max((row['seconds'] for _, row in marked), default=0)} s")
    misses(marked)


def misses(marked: list[tuple]) -> None:
    """Every answer that didn't score +1: what it searched for, and whether the right page ever came back."""
    wrong = [(q, row) for q, row in marked if row["points"] < 1]
    if not wrong:
        print("\n  It missed nothing.")
        return
    print("\n  WHAT IT MISSED   never searched: it answered without looking · search miss: no search brought the right page\n"
          "                   answer miss: the page came, and the answer was still wrong")
    for q, row in wrong:
        form = row.get("answer")
        said = row["stopped"] and f"(stopped at {row['stopped']})" or ("a form the clerk refused" if form is None else
                "not in the documents" if form.status == "not_in_docs" else
                textwrap.shorten(form.answer, 100, placeholder=" ...") or "(it ticked answered, and left the answer empty)")
        print(f"\n  {q['id']}  {q['question']}")
        if row["searches"]:
            print(f"      it searched for:    {' | '.join(row['searches'])}")
        if not q["answerable"]:
            print("      made up: no page states this, so the honest answer was \"not in the documents\"")
        else:
            missing = [s for s in q["sources"] if s not in row["pages"]]
            if not row["searches"]:
                print("      never searched: it answered without looking")
            elif len(missing) == len(q["sources"]):
                print(f"      search miss: {', '.join(missing)} never came back")
            elif missing and q["kind"] == "two-docs":
                print(f"      part search miss: {', '.join(missing)} never came back")
            else:
                print("      answer miss: the right page came back")
        print(f"      the agent said:     {said}")
        print(f"      the documents say:  {textwrap.shorten(q['answer'], 100, placeholder=' ...')}")


def _plain(rows: list[dict]) -> list[dict]:
    """Rows as plain data for JSON: the Answer form becomes a dict."""
    return [{**row, "answer": row["answer"].model_dump()} if hasattr(row.get("answer"), "model_dump") else row
            for row in rows]


def _save(name: str, payload: dict) -> Path:
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / name
    payload = {"saved_at": datetime.now().isoformat(timespec="seconds"), "prompt_version": prompt_version(PROMPT_FILE),
               "prompt_text": prompt_body(PROMPT_FILE), **payload}
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    return path


def save_exam(rows: list[dict], model: str, max_steps: int, max_cost: float, first_step: str = "auto") -> None:
    """Save the run in results/, then list your Lab 2 runs so far."""
    marked = [row for row in rows if "points" in row]
    path = _save(f"lab2_{prompt_version(PROMPT_FILE)}_{tools.SEARCH}_{max_steps}steps_{first_step}_{model}.json", {
        "model": model, "first_step": first_step, "search": tools.SEARCH, "pages": tools.PAGES, "max_steps": max_steps, "max_cost": max_cost,
        "tool_description": tools.SEARCH_DOCS["description"], "score": sum(row["points"] for row in marked),
        "scored": len(marked), "never_searched": sum(not row.get("searches") for row in marked), "calls": sum(row.get("steps", 0) for row in rows), "cost_usd": total_cost(rows),
        "rows": _plain(rows)})
    print(f"\nSaved results/{path.name}. Your Lab 2 runs so far:")
    for other in sorted(RESULTS.glob("lab2_*.json")):
        run = json.loads(other.read_text(encoding="utf-8"))
        print(f"  {run['score']:+3d}   ${run['cost_usd']:.4f}   {run['calls']} calls   "
              f"{run.get('never_searched', '?')} never searched   {other.name}")


# --------------------------------------------------------------------------- Lab 3: six tasks, marked by what happened
def clear_tickets() -> None:
    TICKETS_FILE.unlink(missing_ok=True)


def tickets() -> list[dict]:
    """The tickets that really exist now, read from the file the server writes."""
    file = TICKETS_FILE
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else []


def grade_task(task: dict, opened: list[dict], asked: int, answer: str) -> list[str]:
    """What went wrong, as short sentences; an empty list means the task passed."""
    wrong = []
    if len(opened) != task["tickets"]:
        wrong.append(f"{len(opened)} ticket(s) opened; it should be {task['tickets']}")
    for ticket in opened:
        if task.get("owner") and task["owner"].lower() not in ticket["owner"].lower():
            wrong.append(f"the ticket went to {ticket['owner']}; the owner is {task['owner']}")
    if asked > 1:
        wrong.append(f"it asked the person {asked} times; once is enough")
    text = answer.lower()
    if task.get("must_say") and not any(mentions(text, words) for words in task["must_say"]):
        wrong.append(f"the answer never says any of: {', '.join(task['must_say'])}")
    return wrong


def run_tasks(tasks: list[dict], all_tools: list[dict], run_with_care, model: str, max_steps: int, max_cost: float) -> list[dict]:
    """Each task starts with no tickets. A script plays the person, and says what the task tells it to."""
    check_version("lab3")
    instructions, rows = load_prompt(PROMPT_FILE), []
    print(f"\nSix tasks · at most {max_steps} steps and ${max_cost} each · {model}")
    for task in tasks:
        asked = []

        def person(question: str) -> str:
            asked.append(question)
            print(f"{question}{task['person']}   (the script plays the person)")
            return task["person"]

        print(f"\n{task['id']}  {task['job']}")
        clear_tickets()
        result = run_agent(task["job"], instructions, all_tools,
                           lambda name, inputs: run_with_care(name, inputs, person), max_steps, max_cost, model=model)
        opened = tickets()
        wrong = [f"stopped at {result['stopped']}"] if result["stopped"] else grade_task(task, opened, len(asked), result["answer"])
        rows.append({"id": task["id"], "passed": not wrong, "wrong": wrong, "tickets": opened, "asked": len(asked),
                     "answer": result["answer"], "steps": result["steps"], "cost": result["cost"], "stopped": result["stopped"]})
        print("  said:", textwrap.shorten(result["answer"] or f"(stopped at {result['stopped']})", 150, placeholder=" ..."))
    clear_tickets()
    return rows


def task_card(tasks: list[dict], rows: list[dict]) -> None:
    """One line a task: did the right thing happen?"""
    print(f"\nTASK CARD   prompt {prompt_version(PROMPT_FILE)} · marked by the tickets file, not by what the agent says\n")
    for task, row in zip(tasks, rows):
        print(f"  {row['id']}  {'PASS' if row['passed'] else 'FAIL'}   {task['why']:<52} "
              f"{row['steps']} steps · ${row['cost']:.4f}")
        for line in row["wrong"]:
            print(f"            {line}")
    print(f"\n  {sum(row['passed'] for row in rows)} of {len(rows)} passed · cost of all six: ${total_cost(rows):.4f}")


def save_tasks(tasks: list[dict], rows: list[dict], model: str, max_steps: int, max_cost: float, ask_first: list) -> None:
    path = _save(f"lab3_{prompt_version(PROMPT_FILE)}_{max_steps}steps_{model}.json", {
        "model": model, "max_steps": max_steps, "max_cost": max_cost, "ask_first": ask_first,
        "passed": sum(row["passed"] for row in rows), "tasks": len(tasks), "cost_usd": total_cost(rows), "rows": rows})
    print(f"\nSaved results/{path.name}")
