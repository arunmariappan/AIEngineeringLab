"""Bridge 3: you play the model.      Run it:   uv run bridge3_you_are_the_model.py      (no key, no cost)

You get a question and a list of tools. You can't look anything up: you can only ASK for a tool, in words. This
program runs it and hands you the answer. On Saturday the real model sits in your chair, and the code stays the same.
"""
from bridge3_tools import TOOLS, run_tool

QUESTION = "Are GitHub and Claude both working, and what time is it in India?"
MOST_STEPS = 6


def play() -> None:
    for step in range(1, MOST_STEPS + 1):
        words = input(f"\nstep {step} of {MOST_STEPS} > ").split()
        if not words:
            print("  (nothing asked for)")
        elif words[0] == "answer":
            print(f"\nYOUR ANSWER: {' '.join(words[1:])}\nYou needed {step - 1} tool calls before it.")
            return
        else:
            inputs = {"service": words[1]} if len(words) > 1 else {}
            print("  the tool says:", run_tool(words[0], inputs))
    print("\nSTOPPED: that was your last step. Saturday's agent has a limit like this too.")


if __name__ == "__main__":
    print("YOU ARE THE MODEL. The question:\n ", QUESTION)
    print("\nThe tools you can ask for:")
    for name, tool in TOOLS.items():
        print(f"  {name:<16}{tool.__doc__}")
    print("\nAsk for a tool like this:          service_status github")
    print("When you know enough, type this:   answer   and then your answer, in your own words")
    play()
