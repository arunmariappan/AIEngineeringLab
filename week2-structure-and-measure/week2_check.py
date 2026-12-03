"""Week 2 setup check: run it at home before Saturday.   uv run week2_check.py

It checks your Python, this week's packages, your .env (without ever printing your key), the project
folder, and that your key works, using a FREE token-count call. No paid call is made.
"""
import importlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
problems = []


def check(ok: bool, good: str, bad: str) -> None:
    print(("  OK    " if ok else "  FIX   ") + (good if ok else bad))
    if not ok:
        problems.append(bad)


print("Week 2 setup check\n")
check(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]}", "Python 3.10 or newer is needed: run it with uv run")

for package in ("anthropic", "pydantic", "pytest", "ipykernel", "dotenv"):
    try:
        importlib.import_module(package)
        check(True, f"package {package}", "")
    except ImportError:
        check(False, "", f"package {package} is missing: run this file with `uv run week2_check.py`, not `python`")

env = HERE / ".env"
has_key_line = env.exists() and any(line.startswith("ANTHROPIC_API_KEY=sk-ant-") and "REPLACE_ME" not in line
                                     for line in env.read_text(encoding="utf-8").splitlines())
check(has_key_line, ".env has your class key (not shown)",
      ".env is missing or has no key: copy it from the Week 1 folder (Windows: copy ..\\week1-llm-foundations\\.env .env)")

questions = HERE.parent / "handover" / "questions.jsonl"
check(questions.exists(), "the project folder handover/ is here",
      "handover/ is missing next to this folder: run git pull --no-rebase --no-edit upstream main")

if has_key_line:
    try:
        from common import MODEL, client
        count = client.messages.count_tokens(model=MODEL, messages=[{"role": "user", "content": "Ready for Week 2?"}])
        check(count.input_tokens > 0, f"your key works ({MODEL} counted {count.input_tokens} tokens, free)", "")
    except Exception as err:                       # show the kind of error, never the key
        check(False, "", f"the key didn't work: {type(err).__name__}. Check .env, or post this line in the group")

print()
if problems:
    print(f"{len(problems)} thing(s) to fix. Fix them, run this again, and post the result in the group if you're stuck.")
    sys.exit(1)
print("Ready for Saturday. (Coders, optional: open bridge1_python.py in VS Code and try Run Cell. Bridge 1, step 6.)")
