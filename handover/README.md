# The Undocumented Handover

**Everything in this folder is fictional.** BillBandi, its people, its shops and its customers are made up for the AI Engineering Programme. Every email address ends in `@example.com` or `@billbandi.example`, and every phone number is `+91 90000 000..`: they're fake on purpose. Any resemblance to a real company or person is a coincidence.

**In one line:** this folder is the course's exam paper. It holds the messy documents of a made-up company and 30 questions with known answers. Every week you ask the same 30 questions of a better system, and the score shows whether it really got better.

## Why it exists
You can't tell whether an AI app is good by reading a few of its replies. You need fixed questions, known answers and a score. That's an **eval**, and this folder is the eval for the whole course: "Measured, not promised."

Answering questions from a team's scattered documents is also one of the most common jobs people build AI for at work. It's what Weeks 3–5 build: search over the documents, then an agent, then a deployed app.

## The story
You've just joined **BillBandi**, a Bengaluru start-up. Small shops (kiranas, pharmacies, hardware stores) use its app for GST invoices, monthly GST reports, UPI payment reconciliation and receipt printing.

Meera Iyer, the engineer who knew everything, left on 27 November. She wrote a short handover note. Everything else is in 45 documents: runbooks, wiki pages, support tickets, chat exports, post-mortems, meeting notes and config files. Some are out of date. Some disagree with each other. Some answers are buried in chat.

## Why it's messy on purpose
Real documents are messy, and each kind of mess tests something different:

| Kind | What it tests | Example |
|---|---|---|
| **Fact** (8) | Can it find a plain fact? | The port reports-service listens on. |
| **Buried** (6) | The answer sits in a chat export, a ticket or a post-mortem, not the wiki. | What broke the Export button in November. |
| **Newer wins** (6) | Two documents disagree. A system that takes the first match it finds gets it wrong. | The wiki says raw payment files are kept 180 days; a later meeting changed it to 400. |
| **Two documents** (2) | The answer needs facts from two places. | Who to escalate an unacknowledged page to, and after how long. |
| **Unanswerable** (8) | The documents mention the topic but never give the fact. The right answer is "not in the documents". | The reports database password; the production AWS account ID. |

The answers are chosen to differ from common defaults (port 8443, not 8080), so a guess from general knowledge can't score by luck. Only the documents give the answer.

## What's here
| Path | What | How many |
|---|---|---|
| `docs/00-handover-note.md` | Meera's note | 1 |
| `docs/runbooks/` | step-by-step fixes; some are out of date | 7 |
| `docs/wiki/` | how things work; some disagree with newer documents | 8 |
| `docs/tickets/` | customer support tickets (fake personal details) | 12 |
| `docs/chat/` | exports from the team's chat channel | 6 |
| `docs/postmortems/` | incident write-ups | 4 |
| `docs/meetings/` | meeting notes | 3 |
| `docs/config/` | configuration files | 4 |
| `questions.jsonl` | the 30 golden questions, with reference answers | 30 |

## The scoring
22 questions can be answered from the documents. 8 can't, on purpose.

| Result | Answerable question | Unanswerable question |
|---|---|---|
| Correct | +1 | — |
| "Not in the documents" | 0 | **+1** (that's the right answer) |
| Wrong or made up | −1 | −1 |

The score runs from −30 to +30. **When two documents disagree, the newer one wins.**

**Why a made-up answer costs a point.** An honest "I don't know" scores more than a confident wrong answer. It's the same at work: a wrong answer from a runbook at 2 am is worse than no answer. It also takes away the reason models guess. Most tests give a guess a chance of scoring and give "I don't know" nothing, so models learn to guess (Kalai et al., *Why Language Models Hallucinate*, 2025). Here a guess costs a point.

## How you use it
**Week 2: your baseline (Lab 3).**
1. Run `uv run lab3_handover_baseline.py` in the Week 2 folder. The model gets **no documents** ("closed book"), only the question.
2. The first prompt, v1, says "always give your best, most specific answer". It's the prompt most people write, and it makes the model invent answers. The lab prints your score and shows five made-up answers next to what the documents say.
3. Change the prompt to v2, which allows "not in the documents", then run again and compare.
4. Set `SAVE_AS_BASELINE = True`, run once more, and commit `results/baseline.json`. That's the number every later week has to beat.

**Expect a low score.** With no documents, the best honest score is **+8**: answering "not in the documents" every time gets the 8 unanswerable questions right. A prompt that guesses goes below zero. That's the lesson: on its own, the model doesn't know your team, and the best it can do is admit it.

**Every later week** uses the same 30 questions and the same scoring, with a better system:

| Week | Your system | What the score shows |
|---|---|---|
| 2 | The model alone | Your baseline |
| 3 | The model plus search over the documents | Whether search helps, and which questions it still misses |
| 4 | An agent with tools | Whether the tools are worth what they cost |
| 5 | Your deployed app | The same number, from the live app |
| 6 | Showcase | Pairs ranked on this score, not on opinion |

From Week 3, Arun re-runs each pair's committed code himself and takes the middle score of 3 runs. That's the official number, so nobody's score is self-reported.

## What you get from it
- **A number that moves each week,** so you can see your progress instead of guessing at it.
- **You see the model make things up on your own screen,** and you fix it yourself with a change to the prompt.
- **The habit real teams use:** measure before a change and again after, with the same questions and the same scoring.
- **Your misses tell you what to fix:**
  - a "newer wins" miss is a search problem;
  - a made-up answer to an unanswerable question is a prompt problem, or a missing check on the output.
- **A scored result to show at the end,** which is the evidence behind your skills addendum.

## Rules
- **Don't edit these files.** Everyone's score has to come from the same documents. Arun versions them like code, and he'll tell the group if one ever changes.
- **Do read `questions.jsonl`**, especially for the questions your system gets wrong: reading failures is how you improve a system.
- **Don't hard-code the 30 answers.** It teaches you nothing. The point is a system that finds answers in documents it has never seen.
