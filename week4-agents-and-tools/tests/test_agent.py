"""Tests for agent.py. Run them from the week folder:   uv run pytest tests/test_agent.py

Four of these wait for your three lines (Lab 2, step 1): until then they fail. None of them needs a key: a stand-in
plays the model.
"""
from check_agent import ANSWER, Thing, play, reply, request


def test_line_1_it_stops_when_the_model_is_done():
    result, _, _ = play(ANSWER)
    assert result["answer"] == "the final answer" and result["steps"] == 1


def test_line_2_it_runs_the_tool_the_model_asked_for():
    _, _, ran = play(reply("tool_use", request(1, word="tea")), ANSWER, max_steps=2)
    assert ran[0] == ("look_up", {"word": "tea"})


def test_line_3_the_tools_answer_goes_back_to_the_model():
    _, model, _ = play(reply("tool_use", request(1, word="tea")), ANSWER, max_steps=2)
    last = model.sent[1][-1]
    assert last["role"] == "user"
    assert last["content"][0]["tool_use_id"] == "request-1" and "tea" in last["content"][0]["content"]


def test_two_requests_in_one_reply_go_back_together():
    _, model, ran = play(reply("tool_use", request(1, word="tea"), request(2, word="coffee")), ANSWER, max_steps=2)
    assert len(ran) == 2
    assert [r["tool_use_id"] for r in model.sent[1][-1]["content"]] == ["request-1", "request-2"]


def test_it_never_goes_past_the_step_limit():
    result, model, _ = play(reply("tool_use", request(1, word="tea")), max_steps=3)
    assert len(model.sent) == 3 and "your limit" in result["stopped"]


def test_it_never_goes_far_past_the_cost_limit():
    _, model, _ = play(reply("tool_use", request(1, word="tea")), max_steps=50, max_cost=0.0004)     # $0.00015 a call
    assert len(model.sent) == 3


def test_the_lock_is_only_for_the_first_round():
    _, model, _ = play(reply("tool_use", request(1, word="tea")), max_steps=3, first_step="any")
    assert [call["tool_choice"]["type"] for call in model.calls] == ["any", "auto", "auto"]


def test_a_reply_that_was_cut_off_also_ends_the_loop():
    result, _, _ = play(reply("max_tokens", Thing(type="text", text="half an ans")), max_steps=5)
    assert result["steps"] in (1, 5)           # 1 once line 1 is written; 5 (the limit) before that
