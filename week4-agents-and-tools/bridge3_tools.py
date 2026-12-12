"""Bridge 3: two tools an agent could use, and the line that runs them. You finish that line (Bridge 3 page, step 6).

A tool is an ordinary Python function with a clear name and a clear description. On Saturday the model reads the
name and the description, and ASKS for the tool. It never sees the code, and it can't run anything itself.
"""
from datetime import datetime, timedelta, timezone

import httpx

# Real status pages: free, public, no key. Many companies use this same address ending.
PAGES = {
    "github": "https://www.githubstatus.com/api/v2/status.json",
    "claude": "https://status.claude.com/api/v2/status.json",
    # CHANGE ME (Bridge 3, step 8): add one more service here
}


def service_status(service: str) -> str:
    """Is an online service working right now? Give its name, for example github."""
    if service not in PAGES:
        return f"No service called {service}. Known: {', '.join(PAGES)}"
    try:
        reply = httpx.get(PAGES[service], timeout=10)
        reply.raise_for_status()
    except httpx.HTTPError:
        return f"The status page for {service} couldn't be reached."
    return reply.json()["status"]["description"]


def time_in_india() -> str:
    """The date and time in India right now."""
    india = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(india).strftime("%A %d %B %Y, %H:%M")


TOOLS = {"service_status": service_status, "time_in_india": time_in_india}


def run_tool(name: str, inputs: dict) -> str:
    """Run the tool that was asked for, with its inputs, and hand back what it says, as text."""
    if name not in TOOLS:
        return f"No tool called {name}. Known: {', '.join(TOOLS)}"
    tool = TOOLS[name]
    try:
        return "(not finished yet)"      # YOUR TURN (Bridge 3, step 6): replace "(not finished yet)" with tool(**inputs)
    except TypeError as problem:
        return f"The tool was asked for in the wrong way: {problem}"
