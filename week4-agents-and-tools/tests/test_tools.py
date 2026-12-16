"""Tests for the tools: the search in tools.py and BillBandi's server.   uv run pytest tests/test_tools.py   (no key)"""
import json

import billbandi_server
import evalkit
import mcp_tools
import tools


def test_one_search_gives_five_pages_with_names_and_dates():
    text, failed = tools.run_tool("search_docs", {"query": "payments-sync owner"})
    assert not failed and text.count("<page source=") == 5 and 'date="2026-' in text


def test_a_short_search_finds_both_halves_of_last_weeks_hard_question():
    text, _ = tools.run_tool("search_docs", {"query": "payments-sync owner"})
    assert "00-handover-note.md" in text and "runbooks/payments-sync.md" in text


def test_wrong_requests_come_back_as_text_marked_failed():
    assert tools.run_tool("send_email", {}) == ("No tool called send_email. Known: search_docs", True)
    text, failed = tools.run_tool("search_docs", {"question": "x"})
    assert failed and "wrong way" in text


def test_the_marker_reads_the_same_tickets_file_the_server_writes():
    assert evalkit.TICKETS_FILE == billbandi_server.TICKETS_FILE


def test_the_server_offers_its_tools_and_explains_mistakes():
    """Starts the real server, over MCP."""
    evalkit.clear_tickets()
    server = mcp_tools.connect("billbandi_server.py")
    try:
        offered = {tool["name"]: tool for tool in server.tools}
        assert {"service_status", "open_ticket"} <= set(offered)
        assert all(len(tool["description"]) > 20 for tool in offered.values()), "every tool needs a real description"
        text, failed = server.run("service_status", {"service": "payment-sync"})
        assert failed and "Known: payments-sync" in text
        text, failed = server.run("open_ticket", {"title": "test", "owner": "Sneha Kulkarni"})
        assert not failed and evalkit.tickets() == [{"id": "T-9001", "title": "test", "owner": "Sneha Kulkarni"}]
    finally:
        server.close()
        evalkit.clear_tickets()


def test_claude_code_would_start_the_same_server():
    config = json.loads((evalkit.HERE / ".mcp.json").read_text(encoding="utf-8"))
    assert config["mcpServers"]["billbandi"]["args"] == ["run", "billbandi_server.py"]
