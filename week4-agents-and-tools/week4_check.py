"""Week 4 setup check: run it at home before Saturday.   uv run week4_check.py      (free calls only)

It checks Python, this week's packages, your .env (without ever printing a key), the project folder, your team's git
remotes, and that the tool server starts. Then it tests your Claude key with a free token count.
"""
import importlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
problems = []


def check(ok: bool, good: str, bad: str) -> None:
    print(("  OK    " if ok else "  FIX   ") + (good if ok else bad))
    if not ok:
        problems.append(bad)


print("Week 4 setup check\n")
check(sys.version_info >= (3, 11), f"Python {sys.version.split()[0]}", "Python 3.11 or newer is needed: run it with uv run")
for package in ("anthropic", "mcp", "pydantic", "httpx", "bm25s", "pytest", "ipykernel", "dotenv"):
    try:
        importlib.import_module(package)
        check(True, f"package {package}", "")
    except ImportError:
        check(False, "", f"package {package} is missing: run this file with `uv run week4_check.py`, not `python`")

env = HERE / ".env"
lines = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
has_claude = any(line.startswith("ANTHROPIC_API_KEY=sk-ant-") and "REPLACE_ME" not in line for line in lines)
check(has_claude, ".env has your Claude key (not shown)",
      ".env is missing or has no Claude key: copy it from your Week 3 folder (the setup page, step 2, has the command)")
if any(line.startswith("VOYAGE_API_KEY=") and len(line.strip()) > 20 and "REPLACE_ME" not in line for line in lines):
    print("  OK    .env also has your Voyage AI key (only needed for search by meaning)")
else:
    print("  note  no Voyage AI key in .env: fine, the labs search by keyword")

check((HERE.parent / "handover" / "questions.jsonl").exists(), "the project folder handover/ is here",
      "handover/ is missing next to this folder: run git pull --no-rebase --no-edit upstream main")
saved = sorted((HERE.parent / "week3-rag-and-context" / "results").glob("lab[23]_*.json"))
if saved:
    print(f"  OK    your team's Week 3 results are here ({len(saved)} runs): Lab 2 compares your agent with the best one")
else:
    print("  note  no Week 3 results next to this folder: Lab 2 will compare with Arun's run instead")

try:
    remotes = subprocess.run(["git", "remote", "-v"], cwd=HERE, capture_output=True, text=True, timeout=20).stdout
except (OSError, subprocess.SubprocessError):
    remotes = ""
check("origin" in remotes, "git: origin is your team's repo", "git: no origin remote. Is this folder in a clone of your team's repo?")
check("arunmariappan/AIEngineeringLab" in remotes, "git: upstream is the course repo",
      "git: no upstream remote. Add it: git remote add upstream https://github.com/arunmariappan/AIEngineeringLab.git")

try:
    import mcp_tools
    server = mcp_tools.connect("billbandi_server.py")
    text, failed = server.run("service_status", {"service": "reports-service"})
    check(not failed and "healthy" in text, f"the tool server starts, and offers {len(server.tools)} tools", f"the tool server answered: {text[:80]}")
    server.close()
except (Exception, SystemExit) as err:
    check(False, "", f"the tool server didn't start: {str(err).strip().splitlines()[0] if str(err).strip() else type(err).__name__}")

if has_claude:
    try:
        from common import MODEL, client
        count = client.messages.count_tokens(model=MODEL, messages=[{"role": "user", "content": "Ready for Week 4?"}])
        check(count.input_tokens > 0, f"your Claude key works ({MODEL} counted {count.input_tokens} tokens, free)", "")
    except Exception as err:                       # show the kind of error, never the key
        check(False, "", f"the Claude key didn't work: {type(err).__name__}. Check .env, or post this line in the group")

print()
if problems:
    print(f"{len(problems)} thing(s) to fix. Fix them, run this again, and post the result in the group if you're stuck.")
    sys.exit(1)
print("Ready for Saturday.")
