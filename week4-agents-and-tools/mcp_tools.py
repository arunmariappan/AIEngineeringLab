"""ENGINE ROOM: connects your agent to an MCP server. You don't need it to run the labs.

    server = connect("billbandi_server.py")     starts the server and shakes hands with it
    server.tools                                what it offers, in the shape the model reads
    server.run("service_status", {...})         runs one tool: (its answer as text, whether it failed)

The server is another program on your laptop. This one starts it, and the two talk through the server's input and
output ("stdio"). MCP's Python client is written for code that does many things at once (async); start_blocking_portal
keeps that part on the side, so your agent can stay a plain loop.
"""
import atexit
import sys
from pathlib import Path

from anyio.from_thread import start_blocking_portal
from mcp import Client, StdioServerParameters

HERE = Path(__file__).resolve().parent


class Server:
    """One connected MCP server."""

    def __init__(self, file: str):
        if not (HERE / file).exists():
            raise SystemExit(f"\nSTOP: there's no file called {file} in this folder.")
        command = StdioServerParameters(command=sys.executable, args=[str(HERE / file)], cwd=str(HERE))
        self._portal_manager = start_blocking_portal()
        self._portal = self._portal_manager.__enter__()
        self._client_manager = self._portal.wrap_async_context_manager(Client(command))
        try:
            self._client = self._client_manager.__enter__()
            offered = self._portal.call(self._client.list_tools).tools
        except Exception as err:
            self._portal_manager.__exit__(None, None, None)
            raise SystemExit(f"\nSTOP: {file} didn't start ({type(err).__name__}).\n"
                             f"  Run it on its own to see why:   uv run {file}\n"
                             "  If it prints nothing and waits, it's fine: press Ctrl+C. An error there is the one to fix.")
        self.tools = [{"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
                      for t in offered]
        for tool in self.tools:
            if len(tool["description"].split()) < 4:
                print(f"NOTE: {tool['name']} has no real description, so the model can't tell what it's for. "
                      "Write one in triple quotes, right under its def line.")
        self._file = Path(file).stem
        atexit.register(self.close)

    def run(self, name: str, inputs: dict) -> tuple[str, bool]:
        """Run one tool. An error in the tool comes back as text, marked as failed; it never stops the agent."""
        try:
            result = self._portal.call(self._client.call_tool, name, inputs)
        except Exception as err:
            return f"{name} couldn't be run: {err}", True
        text = "\n".join(block.text for block in result.content if block.type == "text")
        if result.is_error and text.strip() == f"Error executing tool {name}":      # a bug in the tool's own code
            print(f"  ({name} has a bug. See the error by running it alone, for example:\n"
                  f"   uv run python -c \"import {self._file} as s; print(s.{name}(...))\"   with your own values for ...)")
        return text, bool(result.is_error)

    def close(self) -> None:
        """Stop the server. Runs by itself when the program ends."""
        if self._portal is not None:
            portal, self._portal = self._portal, None
            try:
                self._client_manager.__exit__(None, None, None)
            finally:
                self._portal_manager.__exit__(None, None, None)
            del portal


def connect(file: str) -> Server:
    return Server(file)
