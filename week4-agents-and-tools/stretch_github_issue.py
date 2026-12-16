"""FOR CODERS: the ticket becomes real.      Run it:   uv run stretch_github_issue.py "Title" "Text"

In Lab 3 a ticket is a line in a file. Here it's an issue in your team's GitHub repo, made with one web request. Try it
from the terminal first. Then make it a tool: copy open_issue into billbandi_server.py, with @server.tool() above it, and
add "open_issue" to ASK_FIRST in Lab 3, so it never runs without a person's yes.

You need a token that can do only this:
  1. github.com > Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token.
  2. Only your team's repo. Repository permissions: Issues, Read and write. Nothing else. Expiry: 7 days.
  3. Two lines in .env (never commit it, never post it):
       GITHUB_ISSUES_TOKEN=github_pat_...
       GITHUB_ISSUES_REPO=owner/repo
"""
import os
import sys

import httpx

import common  # noqa: F401  (reads .env)


def open_issue(title: str, text: str) -> str:
    """Open an issue in the team's GitHub repo, for a person to work on. Give a short title, and what's wrong."""
    token, repo = os.getenv("GITHUB_ISSUES_TOKEN", ""), os.getenv("GITHUB_ISSUES_REPO", "")
    if not token or "/" not in repo:
        return "Not set up: add GITHUB_ISSUES_TOKEN and GITHUB_ISSUES_REPO to .env (the top of this file says how)."
    try:
        reply = httpx.post(f"https://api.github.com/repos/{repo}/issues", json={"title": title, "body": text}, timeout=15,
                           headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    except httpx.HTTPError as err:
        return f"GitHub couldn't be reached ({type(err).__name__})."
    if reply.status_code == 201:
        return f"Opened {reply.json()['html_url']}"
    why = {401: "the token wasn't accepted", 403: "the token may not open issues in this repo",
           404: "no such repo, or the token can't see it", 410: "issues are switched off in this repo"}
    return f"GitHub said {reply.status_code}: {why.get(reply.status_code, reply.text[:120])}."


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit('Usage: uv run stretch_github_issue.py "Title" "What is wrong"')
    print(open_issue(sys.argv[1], sys.argv[2]))
