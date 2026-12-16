"""THE AGENT'S FIRST TOOL: last week's search over BillBandi's 45 documents.

Three parts, the same three as in Bridge 3: the function, what the model is told about it, and the code that runs it.
"""
import search

SEARCH = "keyword"      # "keyword" (no key needed) or "meaning" (needs your Voyage key)
PAGES = 5               # how many pages one search hands over


def search_docs(query):
    """Find the best pages for a query, and hand them over as one text, each with its file name and date."""
    pages = search.find(query, SEARCH, PAGES)
    return "\n\n".join(f'<page source="{p["source"]}" date="{p["date"] or "unknown"}">\n{p["text"].strip()}\n</page>'
                       for p in pages)


# What the model is told: the tool's name, what it's for, and the one box to fill in. It never sees the function.
SEARCH_DOCS = {
    "name": "search_docs",
    "description": "Search BillBandi's internal documents: runbooks, tickets, chat, meeting notes and settings. "
                   "Returns the 5 best pages. Use it for any question about BillBandi. "
                   "",      # CHANGE ME (Lab 1, step 5): between these quotes, add one sentence about HOW to search
    "input_schema": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "What to search for"}},
        "required": ["query"],
    },
}

TOOLS = {"search_docs": search_docs}


def run_tool(name, inputs):
    """Run the tool that was asked for. Hands back two things: its answer, as text, and whether it failed."""
    if name not in TOOLS:
        return f"No tool called {name}. Known: {', '.join(TOOLS)}", True
    try:
        return TOOLS[name](**inputs), False
    except TypeError as problem:
        return f"The tool was asked for in the wrong way: {problem}", True
