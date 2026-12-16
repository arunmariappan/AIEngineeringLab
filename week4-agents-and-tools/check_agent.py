"""ENGINE ROOM: checks that agent.py is finished, before it costs anything. Labs 2 and 3 call ready() first.

A stand-in plays the model, with a script: first it asks for a tool, then it answers. If your three lines are right,
the agent runs that tool, sends the answer back, and stops. It's free, and it needs no key.

Run it on its own:   uv run check_agent.py
"""
from types import SimpleNamespace as Thing

import agent


def request(number: int, name: str = "look_up", **inputs):
    return Thing(type="tool_use", id=f"request-{number}", name=name, input=inputs)


def reply(stop_reason: str, *blocks):
    usage = Thing(input_tokens=1000, output_tokens=100, cache_creation_input_tokens=0, cache_read_input_tokens=0,
                  output_tokens_details=None)
    return Thing(stop_reason=stop_reason, content=list(blocks), usage=usage, model="stand-in")


class StandIn:
    """Plays the model: gives the scripted replies in order (then repeats the last), and keeps what it was sent."""

    def __init__(self, *script):
        self.script, self.sent, self.calls, self.messages = list(script), [], [], self

    def create(self, **call):
        self.calls.append(call)
        self.sent.append(list(call["messages"]))
        return self.script.pop(0) if len(self.script) > 1 else self.script[0]


def play(*script, **limits) -> tuple[dict, StandIn, list]:
    """Run your agent against the stand-in. Returns its result, the stand-in, and the tools it ran."""
    ran = []

    def run_tool(name, inputs):
        ran.append((name, inputs))
        return f"the answer to {inputs}", False

    model, real = StandIn(*script), agent.client
    agent.client = model
    try:
        result = agent.run_agent("a question", "instructions", [], run_tool, show=lambda line: None, **limits)
    finally:
        agent.client = real
    return result, model, ran


ANSWER = reply("end_turn", Thing(type="text", text="the final answer"))


def problems() -> list[str]:
    """What's still missing in agent.py, line by line. An empty list means it's finished."""
    found = []
    result, _, _ = play(ANSWER)
    if result["answer"] != "the final answer" or result["steps"] != 1:
        found.append("line 1: the model gave its final answer, and your agent didn't stop. "
                     "done should be True when reply.stop_reason isn't \"tool_use\".")
    _, model, ran = play(reply("tool_use", request(1, word="tea")), ANSWER, max_steps=3)
    if ran[:1] != [("look_up", {"word": "tea"})]:
        found.append("line 2: the model asked for a tool, and your agent didn't run it. "
                     "Give run_tool the block's name and the block's input.")
    second = model.sent[1] if len(model.sent) > 1 else []
    last = second[-1] if second else {}
    sent_back = last.get("content") if last.get("role") == "user" and len(second) > 1 else None
    if not isinstance(sent_back, list) or not sent_back or sent_back[0].get("tool_use_id") != "request-1":
        found.append("line 3: the tool's answer never reached the model. "
                     "Append {\"role\": \"user\", \"content\": results} to messages.")
    return found


def ready() -> None:
    """Stop the lab, before any call, if agent.py isn't finished."""
    try:
        missing = problems()
    except Exception as err:
        raise SystemExit(f"\nSTOP: agent.py has an error, so nothing was sent and nothing was spent.\n"
                         f"  {type(err).__name__}: {err}\n  Run   uv run check_agent.py   again after you fix it.")
    if missing:
        raise SystemExit("\nSTOP: agent.py isn't finished yet, so nothing was sent and nothing was spent.\n  - "
                         + "\n  - ".join(missing))
    print("agent.py: all three lines work (checked with a stand-in, free)")


if __name__ == "__main__":
    ready()
