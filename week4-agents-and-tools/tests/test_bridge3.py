"""Tests for bridge3_tools.py. Run them from the week folder:   uv run pytest tests/test_bridge3.py

Two of these wait for your line in bridge3_tools.py (Bridge 3, step 6): until then they fail.
None of them uses the internet: a stand-in answers instead of the real web service.
"""
import httpx

import bridge3_tools
from bridge3_tools import run_tool, service_status


def stand_in(code, data):
    """A web service that always gives the same reply."""
    return lambda url, timeout: httpx.Response(code, json=data, request=httpx.Request("GET", url))


def test_a_tool_reads_the_answer_out_of_the_reply(monkeypatch):
    monkeypatch.setattr(bridge3_tools.httpx, "get", stand_in(200, {"status": {"description": "All good"}}))
    assert service_status("github") == "All good"


def test_a_failed_call_gives_a_sentence_not_a_crash(monkeypatch):
    monkeypatch.setattr(bridge3_tools.httpx, "get", stand_in(500, {}))
    assert "couldn't be reached" in service_status("github")


def test_an_unknown_service_says_what_is_known():
    assert "Known: github, claude" in service_status("payroll")


def test_an_unknown_tool_says_what_is_known():
    assert "Known: service_status, time_in_india" in run_tool("send_email", {})


def test_run_tool_runs_the_tool_that_was_asked_for():
    assert run_tool("service_status", {"service": "payroll"}) == service_status("payroll")


def test_a_wrong_request_is_explained():
    assert "asked for in the wrong way" in run_tool("service_status", {})
