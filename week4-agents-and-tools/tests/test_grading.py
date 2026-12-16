"""Tests for the marking.   uv run pytest tests/test_grading.py   (no key)"""
from evalkit import grade_answer, grade_task, load_jsonl, mentions
from handover_agent import Answer

Q15 = {"answerable": True, "must_include": [["20"], ["minute"]]}
NOBODY = {"answerable": False, "must_include": []}


def said(status, text=""):
    return Answer(status=status, answer=text, sources=[])


def test_numbers_must_stand_alone():
    assert mentions("every 20 minutes", "20") and not mentions("since 2026", "20") and not mentions("1,500 shops", "500")


def test_the_points_are_the_same_as_last_week():
    assert grade_answer(Q15, said("answered", "Every 20 minutes.")) == 1
    assert grade_answer(Q15, said("answered", "Every 30 minutes, since 2026.")) == -1
    assert grade_answer(Q15, said("not_in_docs")) == 0
    assert grade_answer(NOBODY, said("not_in_docs")) == 1
    assert grade_answer(NOBODY, said("answered", "Version 15.")) == -1
    assert grade_answer(Q15, None) == -1


TASK = {"tickets": 1, "owner": "Sneha Kulkarni"}
RIGHT = [{"id": "T-9001", "title": "x", "owner": "Sneha Kulkarni"}]


def test_a_task_is_marked_by_the_tickets_not_the_words():
    assert grade_task(TASK, RIGHT, 1, "Done.") == []
    assert "0 ticket(s)" in grade_task(TASK, [], 1, "I opened a ticket for Sneha Kulkarni.")[0]
    assert "2 ticket(s)" in grade_task(TASK, RIGHT * 2, 1, "Done.")[0]
    assert "the owner is" in grade_task(TASK, [{**RIGHT[0], "owner": "Meera Iyer"}], 1, "Done.")[0]
    assert "asked the person 3 times" in grade_task({"tickets": 0}, [], 3, "It wasn't done.")[0]


def test_every_task_says_what_should_happen():
    tasks = load_jsonl("data/tasks.jsonl")
    assert len(tasks) == 6 and all({"id", "why", "job", "person", "tickets"} <= set(t) for t in tasks)
    assert all(t.get("owner") for t in tasks if t["tickets"])
