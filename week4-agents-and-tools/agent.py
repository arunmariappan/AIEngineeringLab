"""THE AGENT, all of it. You finish it with three lines (Lab 2, step 1).

It's a loop. Ask the model. If it asks for a tool, run the tool, put the answer in the conversation, and go round
again. It ends when the model stops asking, or when it hits your limit: too many steps, or too much money.
"""
from common import MODEL, client, cost_of, text_of


def run_agent(question, instructions, tools, run_tool, max_steps=6, max_cost=0.01, first_step="auto", form=None,
              model=MODEL, show=print):
    messages = [{"role": "user", "content": question}]
    settings = {"effort": "low", "format": form} if form else {"effort": "low"}
    cost = 0

    for step in range(1, max_steps + 1):
        choice = {"type": first_step if step == 1 else "auto"}      # "auto": its choice · "any": it must ask for a tool
        reply = client.messages.create(model=model, max_tokens=2048, system=instructions, tools=tools,
                                       tool_choice=choice, output_config=settings, messages=messages)
        cost = cost + cost_of(reply, model)
        messages.append({"role": "assistant", "content": reply.content})

        done = False          # YOUR LINE 1: change False, so this is True when the model has stopped asking for tools
        if done:
            return {"answer": text_of(reply), "steps": step, "cost": cost, "stopped": "", "messages": messages}
        if cost >= max_cost:
            break

        results = []
        for block in reply.content:
            if block.type == "tool_use":
                show(f"  step {step}: {block.name} {block.input}")
                text, failed = "(not run yet)", True      # YOUR LINE 2: run the tool it asked for, with run_tool(...)
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": text, "is_error": failed})
        # YOUR LINE 3: add one line here, to put results in the conversation as a "user" message

    return {"answer": "", "steps": step, "cost": cost, "stopped": f"your limit: {step} steps, ${cost:.4f}",
            "messages": messages}
