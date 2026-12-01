"""ENGINE ROOM for Bridge 1. You don't need to open this file. (Coders: have a look; it's 50 lines.)

bridge1_python.py uses these functions, and tests/test_bridge1.py tests them. Saturday's labs are built
the same way: a short file you run and read, and an engine room behind it.
"""
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel


class Ticket(BaseModel):
    """A form with two boxes. Pydantic is the clerk: it checks every value that goes in."""
    category: Literal["bug", "feature-request", "question", "billing"]   # tick ONE of these words
    summary: str                                                         # any text


def load_cases(path: Path) -> list[dict]:
    """Read a JSON Lines file (one JSON object per line) into a list of dicts."""
    cases = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():                        # skip blank lines
            cases.append(json.loads(line))      # JSON text -> a Python dict
    return cases


def is_correct(expected: str, got: str) -> bool:
    """True when the two labels match. Capitals and stray spaces don't count: "Bug " equals "bug"."""
    return expected.strip().lower() == got.strip().lower()


def score(cases: list[dict]) -> dict:
    """How often was the model right? Returns the counts, a percentage and the mistakes."""
    right = 0
    mistakes = {}                                       # "expected -> got": how many times
    for case in cases:
        if is_correct(case["expected"], case["got"]):
            right += 1                                  # add one to right
        else:
            key = f"{case['expected']} -> {case['got']}"
            mistakes[key] = mistakes.get(key, 0) + 1    # 0 the first time this mistake is seen, then +1
    if cases:
        percent = round(100 * right / len(cases))
    else:
        percent = 0                                     # no cases: 0, not a crash
    return {"total": len(cases), "right": right, "percent": percent, "mistakes": mistakes}


def save_report(report: dict) -> None:
    """Save the score as JSON in results/, so it can be committed and compared with the next one."""
    Path("results").mkdir(exist_ok=True)
    Path("results/bridge1_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Saved results/bridge1_report.json")
