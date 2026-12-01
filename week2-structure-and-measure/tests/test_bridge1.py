"""Tests for bridge1_scoring.py. Run them from the week folder:   uv run pytest tests/test_bridge1.py

A test is a function whose name starts with test_. Inside it, `assert` lines say what must be true.
pytest finds every test, runs it, and prints a dot for each pass and an F for each failure.
Tests check YOUR code, exactly, every time, for free: no model, no key, no cost.
"""
import pytest
from pydantic import ValidationError

from bridge1_scoring import Ticket, is_correct, score


def test_same_label_is_correct():
    assert is_correct("bug", "bug")


def test_capitals_and_spaces_do_not_count():
    assert is_correct("Bug ", "bug")


def test_different_labels_are_wrong():
    assert not is_correct("bug", "question")


def test_score_counts_and_gives_a_percent():
    cases = [
        {"expected": "bug", "got": "bug"},
        {"expected": "bug", "got": "question"},
    ]
    report = score(cases)
    assert report["right"] == 1
    assert report["percent"] == 50      # CHANGE ME (Bridge 1, step 5): make it 60, run pytest, read the failure, put it back
    assert report["mistakes"] == {"bug -> question": 1}


def test_no_cases_gives_zero_not_a_crash():
    assert score([])["percent"] == 0


def test_ticket_refuses_an_unknown_category():
    with pytest.raises(ValidationError):            # this line must raise a ValidationError
        Ticket.model_validate({"category": "whenever", "summary": "Payments page is down"})
