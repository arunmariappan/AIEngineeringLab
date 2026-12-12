"""LOOK INSIDE search-then-answer: one question, one step at a time, with every value printed.

Run it all:             uv run look_inside.py
Or one step at a time:  open this file in VS Code and press Run Cell above each "# %%" line, from the top.

The page that explains the code behind each step, line by line: exercises/how-the-code-works.html
Steps 1 and 2 are free and need no key. Step 3 on needs your Voyage key; step 7 is one Claude call, about $0.0002.
"""
import handover_rag
import search
from common import load_prompt

QUESTION = "Who owns payments-sync now that Meera has left?"      # CHANGE ME: ask your own question

# %% 1 · THE PAGES: every file in handover/docs becomes one dictionary
pages = search.load_pieces()
first = pages[0]
print("1 · THE PAGES")
print(f"  {len(pages)} pages. Each one is a dictionary with: {', '.join(first)}")
print(f"  the first one: source = {first['source']} · date = {first['date']} · text = {len(first['text'])} characters")

# %% 2 · SEARCH BY KEYWORD: points for the words a page shares with the question
print("\n2 · SEARCH BY KEYWORD, the 5 best pages")
for page, points in search.keyword(QUESTION, 5):
    print(f"  {points:6.2f} points  {page['source']}")

# %% 3 · THE QUESTION, AS NUMBERS: one call to Voyage AI
numbers = search.embed([QUESTION], "query")[0]
print("\n3 · THE QUESTION, AS NUMBERS")
print(f"  {len(numbers)} numbers, starting {[round(n, 4) for n in numbers[:4]]}")

# %% 4 · THE SEARCH DATABASE: the pages and their numbers, kept in the chroma/ folder
stored, by_id = search.collection()
print("\n4 · THE SEARCH DATABASE")
print(f"  {stored.count()} pages in chroma/, each with its own {len(numbers)} numbers")

# %% 5 · SEARCH BY MEANING: the pages whose numbers are nearest the question's
print("\n5 · SEARCH BY MEANING, the 5 nearest pages (1 = the same meaning)")
best = []
for page, closeness in search.meaning(QUESTION, 5):
    print(f"  {closeness:.3f}  {page['source']}")
    best.append(page)

# %% 6 · THE PROMPT: our instructions, the 5 pages and the question, as one long text
prompt = load_prompt(handover_rag.PROMPT_FILE, pages=handover_rag.as_text(best), question=QUESTION)
start = prompt.index("<page source")
print(f"\n6 · THE PROMPT: {len(prompt)} characters. Where the pages begin:\n")
print(prompt[start:start + 300], "...")

# %% 7 · THE ANSWER: one Claude call, which does steps 5 and 6 again and fills in the form
result = handover_rag.answer(QUESTION, search_how="meaning")
print("\n7 · THE ANSWER, as a filled-in form")
print(" ", result["answer"] or result["error"])
print(f"  tokens in: {result['usage']['input_tokens']} · cost: ${result['usage']['cost_usd']:.6f}")
