"""Tests for the ticket form (ticket_form.py, and its two rules in triage.py). No model, no key, no cost:  uv run pytest

These check YOUR code (the form and its rules), exactly, every time. Whether the model fills the
form in correctly is a different question, and that's what the eval in Lab 2 measures.
"""
import pytest
from pydantic import ValidationError

from triage import Ticket, form

# A form that passes every rule. (needs_human is ignored until you add that box to ticket_form.py in Lab 1.)
GOOD = {"priority": "high", "category": "bug", "summary": "Export fails for paid users", "evidence": "blocking month-end",
        "needs_human": True}


def test_a_good_form_passes():
    ticket = Ticket.model_validate(GOOD)
    assert ticket.priority == "high"


def test_capital_letters_are_fixed():
    ticket = Ticket.model_validate({**GOOD, "priority": "High", "category": "BUG"})
    assert (ticket.priority, ticket.category) == ("high", "bug")


def test_a_word_outside_the_list_is_refused():
    with pytest.raises(ValidationError):
        Ticket.model_validate({**GOOD, "priority": "whenever"})


def test_a_long_summary_is_refused():
    eleven_words = "one two three four five six seven eight nine ten eleven"
    with pytest.raises(ValidationError, match="11 words"):
        Ticket.model_validate({**GOOD, "summary": eleven_words})


def test_the_form_allows_no_extra_boxes():
    schema = form()
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) >= {"priority", "category", "summary", "evidence"}


# This test is ready and waiting: it's skipped until you add the needs_human box in Lab 1, and then it runs.
@pytest.mark.skipif("needs_human" not in Ticket.model_fields, reason="waiting for your needs_human box (Lab 1)")
def test_needs_human_must_be_yes_or_no():
    with pytest.raises(ValidationError):
        Ticket.model_validate({**GOOD, "needs_human": "maybe"})


# For coders (Lab 1's EXTEND): add a box or a rule of your own, and a test for it here.
