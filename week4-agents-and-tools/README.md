# Week 4 · An agent: tools, a loop and limits (Saturday 9 January 2027)

Until now your code decided everything: when to search, how many pages, when to stop. This week the model decides.
It asks for a tool, your code runs it, and the answer goes back, until the model is done or hits your limit.

**Before Saturday:** Bridge 3 (`exercises/bridge3.html`), then the setup check: copy `.env` from your Week 3 folder and run
`uv run week4_check.py`.

| Lab | Run | What it is |
|---|---|---|
| 1 · One tool call, by hand | `uv run lab1_one_tool.py` | you do each step of an agent yourself, once |
| 2 · Finish the agent, then measure it | `uv run check_agent.py`, then `uv run lab2_agent.py` | three lines in `agent.py`, one hard question, then last week's 30 questions |
| 3 · Real tools, and limits | `uv run lab3_tools_and_limits.py` | a tool server (MCP), a person's yes, and six tasks marked by what really happened |

Tests, with no key and no cost: `uv run pytest tests/test_agent.py tests/test_tools.py tests/test_grading.py`.

- **YOU OPEN THESE, and every line is explained on the pages:** `tools.py`, `agent.py`, `billbandi_server.py`, the three lab
  files, `prompts/agent.md`, `EVAL-NOTES.md`, `CODE-NOTES.md`.
- **ENGINE ROOM (not needed to run the labs):** `common.py` (helpers and the STOP messages), `search.py` (last week's
  search), `handover_agent.py` (the agent in the exam), `evalkit.py` (the exam and the six tasks), `check_agent.py` (is
  `agent.py` finished?), `mcp_tools.py` (connects to a tool server), `plain_errors.py`.
- **For coders:** `demo_planted_pages.py`, `stretch_tool_runner.py`, `stretch_caching.py`, `stretch_github_issue.py`.
- **The same tools in Claude Code:** `.mcp.json` tells it about `billbandi_server.py`. Start it with `claude-class.cmd`
  (macOS: `./claude-class.sh`).
- **Pretend, on purpose:** the monitoring (`data/status.json`) and the tickets (`tickets.json`). The server, the model and
  the search are real.
