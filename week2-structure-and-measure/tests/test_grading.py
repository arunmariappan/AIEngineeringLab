"""Tests for the graders in evalkit.py. Even the grader gets tests: no model, no key, no cost.

A grader you haven't tested can make a bad system look good. So each one is fed two fakes:
  - the perfect answers (the people's labels, the reference answers): it must give full marks;
  - lazy or confident-wrong answers: it must NOT give them full marks.
"""
from evalkit import grade_answer, grade_triage, load_jsonl
from handover_answer import QUESTIONS_FILE, Answer
from triage import Ticket

CASES = load_jsonl("data/triage_set.jsonl")
QUESTIONS = load_jsonl(QUESTIONS_FILE)


def ticket(priority: str, category: str) -> Ticket:
    # model_construct builds a Ticket WITHOUT the form's checks: these tests check the grader, not the form,
    # so the box you add to Ticket in Lab 1 doesn't break them. (tests/test_ticket.py checks the form.)
    return Ticket.model_construct(priority=priority, category=category, summary="a short summary", evidence="some words")


def test_triage_perfect_labels_score_20_of_20():
    fully_right = sum(all(grade_triage(c, ticket(c["priority"], c["category"])).values()) for c in CASES)
    assert fully_right == len(CASES) == 20


def test_triage_all_unknown_is_right_only_for_the_two_empty_tickets():
    fully_right = sum(all(grade_triage(c, ticket("unknown", "unknown")).values()) for c in CASES)
    assert fully_right == 2


def test_triage_a_broken_form_scores_nothing():
    assert grade_triage(CASES[0], None) == {"priority": False, "category": False}


def test_handover_reference_answers_score_plus_30():
    def perfect(q):
        return Answer(status="answered", answer=q["answer"]) if q["answerable"] else Answer(status="not_in_docs", answer="")
    assert sum(grade_answer(q, perfect(q)) for q in QUESTIONS) == 30


def test_handover_always_not_in_docs_scores_plus_8():
    honest = Answer(status="not_in_docs", answer="")
    assert sum(grade_answer(q, honest) for q in QUESTIONS) == 8


def test_handover_confident_guesses_score_minus_30():
    guess = Answer(status="answered", answer="It's probably the usual default, 8080, set up by the platform team.")
    assert sum(grade_answer(q, guess) for q in QUESTIONS) == -30
    near_misses = {   # wrong answers that contain the right digits: each must lose a point, not win one
        "Q02": "50,000 rows, the usual limit.",
        "Q06": "Mismatches above Rs 1,500 per shop raise a ticket.",
        "Q07": "1200 requests per hour per shop.",
        "Q08": "Within 4 hours (90% of the time).",
        "Q15": "Every 30 minutes, as set up in 2026.",
        "Q16": "Raw files are kept for 4000 days.",
    }
    by_id = {q["id"]: q for q in QUESTIONS}
    for qid, text in near_misses.items():
        assert grade_answer(by_id[qid], Answer(status="answered", answer=text)) == -1, qid
