"""Bridge 3: call a web service, and the Python an agent needs. No API key needed.

Run it:    uv run bridge3_python.py
Or one step at a time: open this file in VS Code and press Run Cell above each "# %%" line, from the top.

The tools, and the line you finish, are in bridge3_tools.py.
"""
# %% 1 · CALL A WEB SERVICE: is GitHub working right now?
import httpx

import plain_errors  # noqa: F401  (a short STOP message if there's no internet)

reply = httpx.get("https://www.githubstatus.com/api/v2/status.json", timeout=10)
data = reply.json()
print("1 · CALL A WEB SERVICE")
print("  status code:", reply.status_code)
print("  it says:    ", data["status"]["description"])

# %% 2 · A TOOL is the same call, inside a function with a name and a description
from bridge3_tools import run_tool, service_status  # noqa: E402

print("\n2 · A TOOL")
print("  its name:       ", service_status.__name__)
print("  its description:", service_status.__doc__)
print("  its answer:     ", service_status("github"))

# %% 3 · WHEN IT GOES WRONG: a tool answers with a sentence, it doesn't crash
print("\n3 · WHEN IT GOES WRONG")
print(" ", service_status("payroll"))

# %% 4 · A REQUEST is only a note: the tool's name, and what to give it
request = {"name": "service_status", "input": {"service": "claude"}}
answer = run_tool(request["name"], request["input"])
print("\n4 · RUN WHAT WAS ASKED FOR")
print("  asked for:", request)
print("  answer:   ", answer)

# %% 5 · THE CONVERSATION is a list, and it grows
messages = [{"role": "user", "content": "Is Claude working right now?"}]
messages.append({"role": "assistant", "content": request})
messages.append({"role": "user", "content": answer})
print("\n5 · THE CONVERSATION")
for message in messages:
    print(f"  {message['role']:<10}{message['content']}")
