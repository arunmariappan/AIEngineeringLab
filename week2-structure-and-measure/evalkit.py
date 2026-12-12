"""ENGINE ROOM for Labs 2 and 3. You don't need it to run the labs;
the page "How the code works" explains the parts that matter.

It sits the exam (run), marks it (the graders), prints the mark sheet, and saves every run.
(Coders: read the two graders, grade_triage and grade_answer; they're a few lines each.)

Three rules make these numbers worth trusting:
1. A plumbing failure (no network, a rate limit, a server error) is NOT a wrong answer. It's counted
   as an "error" and left out of the score. A reply that breaks the form IS the model's fault: it's
   counted as "invalid" and marked wrong. If the key is wrong, or the first three calls all fail, the run
   stops and saves nothing, so a 0 that means nothing can't replace a real score.
2. Every row records which model actually answered, its tokens (thinking included) and its cost.
3. Every run is saved as JSON in results/, so you can commit it and compare runs.
"""
import json
import re
import textwrap
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import anthropic

RESULTS = Path(__file__).resolve().parent / "results"


def load_jsonl(path: Path) -> list[dict]:
    """One JSON object per line -> a list of dicts (Bridge 1, step 2)."""
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


# --------------------------------------------------------------------------- sitting the exam
def stop_run(err: anthropic.APIError) -> None:
    """Every call so far has failed. Stop here, before anything is saved."""
    if isinstance(err, anthropic.APIConnectionError):
        raise err                                  # common.py prints "STOP: the API couldn't be reached"
    raise SystemExit("\nSTOP: the first calls got no reply, so nothing was saved. Your earlier results are safe.\n"
                     "  Wait 30 seconds and run it again.\n"
                     f"  Still stuck? Post this line in the group: {type(err).__name__}: {str(err)[:150]}")


def run_cases(cases: list[dict], ask) -> list[dict]:
    """Call ask(case) for every case, one at a time, and time each one. ask returns the app's result dict."""
    rows = []
    for number, case in enumerate(cases, start=1):
        print(f"  {number}/{len(cases)}  {case['id']}", end="\r", flush=True)
        started = time.time()
        try:
            result = ask(case)
        except anthropic.AuthenticationError:      # a wrong key fails every call: stop at the first one
            raise
        except anthropic.APIError as err:          # no network, a busy API (429), a server error: plumbing, not the model
            rows.append({"id": case["id"], "status": "error", "error": f"{type(err).__name__}: {err}"})
            failed = sum(row["status"] == "error" for row in rows)
            if failed == len(rows) == min(3, len(cases)):
                stop_run(err)
            continue
        result["seconds"] = round(time.time() - started, 1)
        result["id"] = case["id"]
        result["status"] = "ok" if result.get("error") is None else "invalid"
        rows.append(result)
    print(" " * 40, end="\r")
    return rows


def run_triage_eval(answer_key: list[dict], triage_one, model: str, runs: int = 1) -> list[list[dict]]:
    """Lab 2: triage every ticket in the answer key, `runs` times, and mark each one."""
    everything = []
    for run in range(1, runs + 1):
        if runs > 1:
            print(f"run {run} of {runs}")
        rows = run_cases(answer_key, lambda case: triage_one(case["text"], model=model))
        for row, case in zip(rows, answer_key):
            if row["status"] != "error":                       # plumbing errors aren't marked
                row["grade"] = grade_triage(case, row.get("ticket"))
        everything.append(rows)
    return everything


def run_handover(questions: list[dict], answer_one, model: str) -> list[dict]:
    """Lab 3: ask every Handover question once, and give each answer its points."""
    rows = run_cases(questions, lambda q: answer_one(q["question"], model=model))
    for row, question in zip(rows, questions):
        if row["status"] != "error":
            row["points"] = grade_answer(question, row.get("answer"))
    return rows


# --------------------------------------------------------------------------- the graders (coders: read these)
TRIAGE_FIELDS = ("priority", "category")


def grade_triage(case: dict, ticket) -> dict:
    """Lab 2's code grader: does each label match the person's label? Exact match, no partial credit."""
    if ticket is None:                         # the reply broke the form: every field counts as wrong
        return {field: False for field in TRIAGE_FIELDS}
    return {field: getattr(ticket, field) == case[field] for field in TRIAGE_FIELDS}


def mentions(text: str, phrase: str) -> bool:
    """Does the answer say this? A number must stand on its own: "20" doesn't match "2026", "500" doesn't match "1,500"."""
    phrase = phrase.lower()
    if not any(ch.isdigit() for ch in phrase):
        return phrase in text
    return re.search(r"(?<![\d.,])" + re.escape(phrase) + r"(?![\d]|[.,]\d)", text) is not None


def grade_answer(question: dict, answer) -> int:
    """Lab 3's scoring: +1 correct, 0 an honest "not in the docs", -1 wrong or made up.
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


# --------------------------------------------------------------------------- mark sheets, for people
def fully_right(rows: list[dict]) -> tuple:
    """(how many were fully right, how many were marked)"""
    marked = [row for row in rows if row["status"] != "error"]
    return sum(all(row["grade"].values()) for row in marked), len(marked)


def mark_sheet(answer_key: list[dict], runs: list[list[dict]], version: str, model: str) -> None:
    """Lab 2's report: the score, one mark per ticket, then every wrong one next to its rule."""
    rows = runs[-1]
    right, marked = fully_right(rows)
    print(f"MARK SHEET   prompt {version} · {model}\n")
    marks = []
    for row in rows:
        word = "no reply" if row["status"] == "error" else ("right" if all(row["grade"].values()) else "WRONG")
        marks.append(f"{row['id']} {word:<9}")
    for start in range(0, len(marks), 5):
        print("  " + " ".join(marks[start:start + 5]))
    print(f"\n  SCORE: {right} of {marked} fully right")
    for field in TRIAGE_FIELDS:
        field_right = sum(row["grade"][field] for row in rows if row["status"] != "error")
        print(f"    {field} right: {field_right} of {marked}")
    if len(runs) > 1:
        scores = [fully_right(r)[0] for r in runs]
        print(f"    all {len(runs)} runs: {', '.join(map(str, scores))}")
        if min(scores) == max(scores):
            print("    The same every time: on this exam, today, the score didn't wobble.")
        else:
            print(f"    The wobble: {min(scores)} to {max(scores)}. A change smaller than that could be luck.")
    invalid = sum(row["status"] == "invalid" for row in rows)
    print(f"    forms the clerk refused (marked wrong): {invalid} · no reply from the API (not marked): {len(rows) - marked}")
    print(f"    cost of this run: ${total_cost(rows):.4f} · answered by: {', '.join(sorted(served_models(rows))) or 'nobody'}")

    mixups = Counter()
    wrong = [(case, row) for case, row in zip(answer_key, rows) if row["status"] != "error" and not all(row["grade"].values())]
    if wrong:
        print("\n  THE WRONG ONES (read these: they tell you what to fix)")
    for case, row in wrong:
        got = row.get("ticket")
        print(f'\n  {case["id"]}  "{textwrap.shorten(case["text"], 88, placeholder=" ...")}"')
        print(f"      answer key:  {case['priority']} / {case['category']}")
        print(f"      model said:  {f'{got.priority} / {got.category}' if got else 'a form the clerk refused'}")
        if case.get("note"):
            print(f"      the rule:    {case['note']}")
        for field in TRIAGE_FIELDS:
            if got and not row["grade"][field]:
                mixups[f"{field} {case[field]} -> {getattr(got, field)}"] += 1
    if mixups:
        worst, times = mixups.most_common(1)[0]
        print(f"\n  Most common mix-up (answer key -> model): {worst}, {times} time(s).")


def score_card(questions: list[dict], rows: list[dict], version: str, model: str) -> None:
    """Lab 3's report: the score, the counts behind it, and made-up answers next to what the documents say."""
    marked = [(q, row) for q, row in zip(questions, rows) if row["status"] != "error"]
    total = sum(row["points"] for _, row in marked)

    def count(answerable: bool, points: int) -> int:
        return sum(1 for q, row in marked if q["answerable"] == answerable and row["points"] == points)

    print(f"SCORE CARD   prompt {version} · {model}\n")
    print(f"  SCORE: {total:+d}     (from -30 to +30; with no documents, the best honest score is +8)\n")
    print(f'  22 questions the documents answer:   correct {count(True, 1)} · honest "not in the documents" {count(True, 0)} '
          f"· wrong or made up {count(True, -1)}")
    print(f"   8 questions nobody can answer:      honest {count(False, 1)} · made up {count(False, -1)}")
    print(f"  forms the clerk refused: {sum(row['status'] == 'invalid' for row in rows)} · "
          f"no reply from the API (not marked): {len(rows) - len(marked)}")
    slowest = max((row["seconds"] for _, row in marked), default=0)
    print(f"  cost of this run: ${total_cost(rows):.4f} · slowest answer: {slowest} s · "
          f"answered by: {', '.join(sorted(served_models(rows))) or 'nobody'}")
    made_up = [(q, row) for q, row in marked if row["points"] == -1 and row.get("answer")]
    if made_up:
        print("\n  MADE UP, next to what the documents really say (the first five)")
    for q, row in made_up[:5]:
        print(f"\n  {q['id']}  {q['question']}")
        print(f"      the model said:     {textwrap.shorten(row['answer'].answer, 110, placeholder=' ...')}")
        print(f"      the documents say:  {textwrap.shorten(q['answer'], 110, placeholder=' ...')}")


# --------------------------------------------------------------------------- saving and comparing
def save(name: str, payload: dict) -> Path:
    RESULTS.mkdir(exist_ok=True)
    payload = {"saved_at": datetime.now().isoformat(timespec="seconds"), **payload}
    path = RESULTS / name
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    return path


def _plain(rows: list[dict], key: str) -> list[dict]:
    """Rows as plain data: the Ticket or Answer object becomes a dict, so it can be saved as JSON."""
    return [{**row, key: row[key].model_dump()} if row.get(key) is not None else row for row in rows]


def save_triage(runs: list[list[dict]], version: str, model: str) -> None:
    summary = []
    for number, rows in enumerate(runs, start=1):
        right, marked = fully_right(rows)
        summary.append({"run": number, "fully_right": right, "graded": marked, "cost_usd": total_cost(rows)})
    path = save(f"triage_{version}_{model}.json",
                {"prompt_version": version, "model": model, "runs": summary, "rows": _plain(runs[-1], "ticket")})
    print(f"\nSaved results/{path.name}. Your runs so far:")
    for other in sorted(RESULTS.glob("triage_*.json")):
        data = json.loads(other.read_text(encoding="utf-8"))
        print(f"  {other.name}: " + ", ".join(f"{s['fully_right']} of {s['graded']}" for s in data["runs"]))


def save_handover(rows: list[dict], version: str, model: str, as_baseline: bool) -> None:
    marked = [row for row in rows if row["status"] != "error"]
    payload = {"prompt_version": version, "model": model, "score": sum(row["points"] for row in marked),
               "scored": len(marked), "rows": _plain(rows, "answer")}
    path = save(f"handover_{version}_{model}.json", payload)
    print(f"\nSaved results/{path.name}. Your runs so far:")
    for other in sorted(RESULTS.glob("handover_*.json")):
        print(f"  {other.name}: {json.loads(other.read_text(encoding='utf-8'))['score']:+d}")
    if as_baseline:
        save("baseline.json", payload)
        print("Saved results/baseline.json: commit it. This is the number Week 3 has to beat.")


def total_cost(rows: list[dict]) -> float:
    return round(sum(row.get("usage", {}).get("cost_usd", 0) for row in rows), 6)


def served_models(rows: list[dict]) -> set:
    return {row["usage"]["model"] for row in rows if "usage" in row}
