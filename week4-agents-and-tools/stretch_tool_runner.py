"""FOR CODERS: the same agent with the SDK's ready-made loop.      Run it:   uv run stretch_tool_runner.py

You wrote the loop by hand, so you know what it does. The SDK has one too (in beta): you give it ordinary functions, it
builds the forms from their names, types and descriptions, and it goes round for you. Compare the two, and ask what each
one hides. Where would you put the person's yes here?   Docs: platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner
"""
from anthropic import beta_tool

import tools
from common import MODEL, client, cost_of, load_prompt, text_of

QUESTION = "Shops say their UPI payments are missing after month-end. Where do you look first, and who owns the fix?"


@beta_tool
def search_docs(query: str) -> str:
    """Search BillBandi's internal documents: runbooks, tickets, chat, meeting notes and settings.

    Args:
        query: What to search for, in a few words.
    """
    print("  it searched for:", query)
    return tools.search_docs(query)


runner = client.beta.messages.tool_runner(
    model=MODEL, max_tokens=2048, system=load_prompt("prompts/agent.md"), tools=[search_docs], max_iterations=6,
    output_config={"effort": "low"}, messages=[{"role": "user", "content": QUESTION}])

print("QUESTION:", QUESTION)
cost, steps, message = 0, 0, None
for message in runner:                  # one round each time; it stops by itself when the model is done
    cost, steps = cost + cost_of(message), steps + 1
print("ANSWER:", text_of(message))
print(f"  {steps} steps · ${cost:.5f}")
