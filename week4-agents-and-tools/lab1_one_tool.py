"""Lab 1: one tool call, by hand.      Run it:   uv run lab1_one_tool.py      (2 calls, well under a cent)

There's no loop here, and nothing is hidden: you do each step of an agent yourself, once.
"""
import json

import tools
from common import MODEL, client, load_prompt, text_of

QUESTION = "Who owns payments-sync now that Meera has left?"
INSTRUCTIONS = load_prompt("prompts/agent.md")

# %% 1 · WHAT THE MODEL SEES of your tool: a name, a description, and a box to fill in. Not the code.
print("1 · WHAT THE MODEL SEES")
print(json.dumps(tools.SEARCH_DOCS, indent=2))

# %% 2 · ASK.   PREDICT first: will it answer, or ask for the tool? What will it search for?
messages = [{"role": "user", "content": QUESTION}]
reply = client.messages.create(model=MODEL, max_tokens=2048, system=INSTRUCTIONS, tools=[tools.SEARCH_DOCS],
                               output_config={"effort": "low"}, messages=messages)
print("\n2 · THE REPLY IS NOT AN ANSWER")
print("  stop_reason:", reply.stop_reason)
requests = [block for block in reply.content if block.type == "tool_use"]
for request in requests:
    print("  it asks for:", request.name, request.input)

# %% 3 · RUN IT. The model can't: your code does.
results = []
print("\n3 · YOUR CODE RUNS IT, and finds these pages")
for request in requests:
    text, failed = tools.run_tool(request.name, request.input)
    results.append({"type": "tool_result", "tool_use_id": request.id, "content": text, "is_error": failed})
    print("  for:", request.input.get("query"))
    for line in text.splitlines():
        if line.startswith("<page source="):
            print("    ", line.split('"')[1])

# %% 4 · SEND IT BACK: the question, its request and your result, all in one list
messages.append({"role": "assistant", "content": reply.content})
if results:
    messages.append({"role": "user", "content": results})
    reply = client.messages.create(model=MODEL, max_tokens=2048, system=INSTRUCTIONS, tools=[tools.SEARCH_DOCS],
                                   output_config={"effort": "low"}, messages=messages)
print("\n4 · AND NOW?")
print("  stop_reason:", reply.stop_reason)
print("  ", text_of(reply) or "It asks again: " + str([b.input for b in reply.content if b.type == "tool_use"]))
# CHANGE ME (Lab 1, step 5): now add one sentence to the tool's description in tools.py, and run this file again.
