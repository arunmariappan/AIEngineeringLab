"""FOR CODERS: what does it cost to send the same text again?      Run it:   uv run stretch_caching.py      (under a cent)

Every round of the loop sends the whole conversation again: the instructions, the tools, every page found so far. With
prompt caching the API keeps what you sent for five minutes and charges a tenth of the price to read it again (and a
quarter more than normal to store it the first time). One extra argument: cache_control.

The same question, with and without it. Short conversations may not gain anything: measure before you believe.
Docs: platform.claude.com/docs/en/build-with-claude/prompt-caching
"""
import tools
from common import MODEL, client, cost_of, load_prompt

QUESTION = "Shops say their UPI payments are missing after month-end. Where do you look first, and who owns the fix?"


def ask(**extra) -> None:
    messages, total = [{"role": "user", "content": QUESTION}], 0
    for step in range(1, 7):
        reply = client.messages.create(model=MODEL, max_tokens=2048, system=load_prompt("prompts/agent.md"),
                                       tools=[tools.SEARCH_DOCS], output_config={"effort": "low"}, messages=messages, **extra)
        total += cost_of(reply)
        u = reply.usage
        print(f"  step {step}: {u.input_tokens:>5} new · {u.cache_creation_input_tokens or 0:>5} stored · "
              f"{u.cache_read_input_tokens or 0:>5} read back · {u.output_tokens:>4} out · ${cost_of(reply):.6f}")
        messages.append({"role": "assistant", "content": reply.content})
        if reply.stop_reason != "tool_use":
            break
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b.id, "content": tools.run_tool(b.name, b.input)[0]}
            for b in reply.content if b.type == "tool_use"]})
    print(f"  total: ${total:.6f}\n")


print("WITHOUT CACHING (tokens in, step by step)")
ask()
print("WITH CACHING")
ask(cache_control={"type": "ephemeral"})
