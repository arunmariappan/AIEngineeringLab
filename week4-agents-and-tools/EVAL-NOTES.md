# Eval notes · Week 4

Fill in the blanks and commit this file in your team's repo: it's part of your Week 4 checkpoint. One short line is enough for each.

Team:

## Lab 1 · one tool call, by hand
- We asked: "Who owns payments-sync now that Meera has left?" The model searched for: ______
- The sentence we added to the tool's description: ______
- After that, it searched for: ______. Was the right page (00-handover-note.md) still among the 5? yes / no. The answer: right / wrong

## Lab 2 · the agent, measured
- Last week (search, then answer): score ___, $___ a run. We predicted ___ for the agent.
- As it came: score ___, $___ a run. It answered ___ of 30 without searching.
- With a RULE in the prompt (v2, "always search"): score ___. Without searching: ___ of 30.
- With a LOCK in the code (FIRST_STEP = "any"): score ___. Without searching: ___ of 30.
- What's the difference between a rule and a lock? In one sentence: ______
- **Is the agent worth it, for these 30 questions?** In one sentence, with a number: ______

## Lab 3 · real tools, and limits
- With MAX_STEPS = 2, our job ended like this: ______
- Our team's own tool is called ______. Its description says: ______
- Six tasks: ___ of 6 passed. One that failed, and why (or the one we trusted least): ______
- One thing our agent must never do without a person's yes: ______
