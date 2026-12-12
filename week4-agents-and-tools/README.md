# Week 4 · An agent: tools, a loop and limits (Saturday 19 December)

Until now your code decided everything: when to search, how many pages, when to stop. This week the model decides.
It asks for a tool, your code runs it, and the answer goes back, until the model is done or hits your limit.

**Before Saturday:** work through Bridge 3, about 45 minutes: call a web service, then the Python an agent needs.
It's on this week's pages (`exercises/bridge3.html`, also linked in the WhatsApp group). No key needed.

```
uv run bridge3_python.py                 # call a web service, then use it as a tool
uv run pytest tests/test_bridge3.py      # two tests wait for your one line
uv run bridge3_you_are_the_model.py      # you play the model
```

The labs, the setup check and the rest of this week's pages arrive in this folder on Friday 18 December.
