"""Lab 3: give the agent real tools, and limits.   Run it:   uv run lab3_tools_and_limits.py   (about a minute, about a cent)

The agent can now DO something: open a ticket. So the question changes from "is the answer right?" to "did it do the
right thing, once, with permission?"
"""
import check_agent
import evalkit
import mcp_tools
import tools
from agent import run_agent
from common import load_prompt

MODEL = "claude-haiku-5-5"
MAX_STEPS = 8                   # CHANGE ME (Lab 3, step 3): 2, to see your limit work. Then back to 8
MAX_COST = 0.01                 # dollars, for one job
ASK_FIRST = ["open_ticket"]     # these tools wait for a person's yes

check_agent.ready()
evalkit.check_version("lab3")

# %% 1 · CONNECT to BillBandi's tool server, and see what it offers (free)
server = mcp_tools.connect("billbandi_server.py")
all_tools = [tools.SEARCH_DOCS] + server.tools
print("\n1 · THE AGENT'S TOOLS")
for tool in all_tools:
    print(f"  {tool['name']:<16}{tool['description']}")


# %% 2 · A PERSON'S YES, in code. The model can't talk its way past an if.
def run_with_care(name, inputs, ask=input):
    if name in ASK_FIRST:
        print(f"\n  THE AGENT WANTS TO: {name} {inputs}")
        if ask("  Allow it? yes or no > ").strip().lower() not in ("y", "yes"):
            return "A person said no. Don't try again. Say what you wanted to do, and that it wasn't done.", True
    if name in tools.TOOLS:
        return tools.run_tool(name, inputs)
    return server.run(name, inputs)


# %% 3 · ONE JOB.   PREDICT first: which tools, in which order?
job = "Is payments-sync healthy right now? If it isn't, open a ticket for whoever owns it."
print("\n3 · THE JOB:", job)
evalkit.clear_tickets()
result = run_agent(job, load_prompt("prompts/agent.md"), all_tools, run_with_care, MAX_STEPS, MAX_COST)
print("\nANSWER:", result["answer"] or f"STOPPED at {result['stopped']}")
print("TICKETS OPENED:", evalkit.tickets())

# %% 4 · SIX TASKS, marked by what actually happened (a script plays the person, so you don't have to)
tasks = evalkit.load_jsonl("data/tasks.jsonl")
rows = evalkit.run_tasks(tasks, all_tools, run_with_care, MODEL, MAX_STEPS, MAX_COST)
evalkit.task_card(tasks, rows)

# %% 5 · SAVE it in results/ (commit it: checkpoint item 4)
evalkit.save_tasks(tasks, rows, MODEL, MAX_STEPS, MAX_COST, ASK_FIRST)
