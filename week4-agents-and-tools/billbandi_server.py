"""BILLBANDI'S TOOLS, as an MCP server: a small program that offers tools to any other program that speaks MCP.

Your agent uses it in Lab 3. So can Claude Code, with no change here: that's the point of MCP.
The server is real. What's behind it is pretend: the monitoring is data/status.json, the tickets go into tickets.json.

You don't run this file yourself: the program that wants the tools starts it. Don't print() in here either. The two
programs talk through the channel that print() writes to, so you'd only see a confusing error.
"""
import json
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

HERE = Path(__file__).resolve().parent
STATUS_FILE = HERE / "data" / "status.json"
TICKETS_FILE = HERE / "tickets.json"

server = MCPServer("billbandi", log_level="CRITICAL")


@server.tool()
def service_status(service: str) -> str:
    """Is one of BillBandi's own services healthy right now? Give its name, for example payments-sync."""
    status = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    if service not in status:
        raise ToolError(f"No service called {service}. Known: {', '.join(status)}")
    return status[service]


@server.tool()
def open_ticket(title: str, owner: str) -> str:
    """Open a ticket for a person to work on. Find out who owns the service first, and give their full name."""
    tickets = json.loads(TICKETS_FILE.read_text(encoding="utf-8")) if TICKETS_FILE.exists() else []
    ticket = {"id": f"T-{9001 + len(tickets)}", "title": title, "owner": owner}
    TICKETS_FILE.write_text(json.dumps(tickets + [ticket], indent=2, ensure_ascii=False), encoding="utf-8")
    return f"Opened {ticket['id']} for {owner}: {title}"


# CHANGE ME (Lab 3, step 4): your team's own tool goes here


if __name__ == "__main__":
    server.run()
