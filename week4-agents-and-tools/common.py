"""ENGINE ROOM: helpers every Week 4 lab shares. You don't need it to run the labs.

You met all three in Weeks 1 and 2; here they live in one place.

text_of(message)            the answer's text blocks, picked by type (the first block may be thinking)  Week 1, Lab 1
load_prompt(file, **values) a versioned prompt file, '#' header lines dropped, {placeholders} filled    Week 1, Lab 3
cost_of(message, model)     the price of one call, in dollars                                          Week 1, Lab 2

It also turns setup problems (no key, a wrong key, no network) into a short STOP message, for both keys:
your Claude key (ANTHROPIC_API_KEY) and, only for search by meaning, your Voyage AI key (VOYAGE_API_KEY).
"""
import os
import sys
from pathlib import Path

from anthropic import Anthropic, APIConnectionError, AuthenticationError
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")   # a terminal that can't show a character prints "?" instead of crashing

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")
client = Anthropic(max_retries=5)    # reads ANTHROPIC_API_KEY from .env; waits and retries if the API is busy (429)

MODEL = "claude-haiku-5-5"

# USD per million tokens. Verify before quoting: platform.claude.com/docs/en/about-claude/pricing (checked 13 Dec 2026).
PRICES = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00},
}
LONG_PROMPT_THRESHOLD = 100_000      # Haiku 5.5: past 100K input tokens every rate is x5 (Week 1's cliff)


def text_of(message) -> str:
    """Pick text blocks by type - the first block may be a `thinking` block."""
    return "".join(block.text for block in message.content if block.type == "text")


def prompt_body(path: Path) -> str:
    """A prompt file without its '#' header lines: the part the model reads."""
    lines = (HERE / path).read_text(encoding="utf-8").splitlines()
    return "\n".join(line for line in lines if not line.startswith("#")).strip()


def load_prompt(path: Path, **values: str) -> str:
    """Load a versioned prompt file, drop '#' header lines, fill {placeholders} (not str.format: braces are safe)."""
    body = prompt_body(path)
    for key, value in values.items():
        body = body.replace("{" + key + "}", value)
    return body


def prompt_version(path: Path) -> str:
    """The `# version:` line from a prompt file's header, e.g. "v1"."""
    for line in (HERE / path).read_text(encoding="utf-8").splitlines():
        if line.startswith("# version:"):
            return line.split(":", 1)[1].strip()
    return "unversioned"


def cost_of(message, model: str = MODEL) -> float:
    """What one call cost, in dollars: tokens in, tokens out (thinking included), and anything read from or written to
    the prompt cache (a tenth of the price to read, a quarter more to write; stretch_caching.py uses it)."""
    usage, rate = message.usage, PRICES[model]
    written, cached = usage.cache_creation_input_tokens or 0, usage.cache_read_input_tokens or 0
    times = 5 if model == "claude-haiku-5-5" and usage.input_tokens + written + cached > LONG_PROMPT_THRESHOLD else 1
    tokens_in = usage.input_tokens + 1.25 * written + 0.1 * cached
    return (tokens_in * rate["input"] + usage.output_tokens * rate["output"]) * times / 1_000_000


# --------------------------------------------------------------------------- setup problems, in plain words
NO_KEY = r"""
STOP: your Claude key isn't in this folder yet.
  1. Copy the file called .env from your Week 3 folder into this one:
       Windows:  copy ..\week3-rag-and-context\.env .env
       macOS:    cp ../week3-rag-and-context/.env .env
  2. Check it:   uv run week4_check.py"""

BAD_KEY = """
STOP: the API didn't accept the Claude key in .env.
  Copy .env again from your Week 3 folder, then check it:   uv run week4_check.py"""

NO_NETWORK = """
STOP: the API couldn't be reached.
  Check your internet. On a work laptop, try your phone's hotspot. Then:   uv run week4_check.py
  Still stuck? Post this line in the group:"""

KEYWORD_INSTEAD = '  Or use SEARCH = "keyword" in tools.py: it needs no Voyage key.'

VOYAGE_NO_KEY = """
STOP: search by meaning needs your Voyage AI key, and it isn't in .env yet.
  Your Week 3 folder's .env has it, on the line that starts VOYAGE_API_KEY= . Copy that .env here.
  Then check it:   uv run week4_check.py
""" + KEYWORD_INSTEAD

VOYAGE_BAD_KEY = """
STOP: Voyage AI didn't accept the key in .env (the VOYAGE_API_KEY line).
  Copy .env again from your Week 3 folder. Then:   uv run week4_check.py
""" + KEYWORD_INSTEAD

VOYAGE_BUSY = """
STOP: Voyage AI says too many requests, and waiting didn't help.
  Wait one minute and run it again. If the whole room sees this, tell Arun.
""" + KEYWORD_INSTEAD

VOYAGE_NO_NETWORK = """
STOP: Voyage AI couldn't be reached.
  Check your internet. On a work laptop, try your phone's hotspot. Then:   uv run week4_check.py
""" + KEYWORD_INSTEAD

CHROMA_BROKEN = """
STOP: the search database in the chroma/ folder couldn't be opened.
  Delete the chroma/ folder (it's yours, and nothing in it is lost) and run again: it rebuilds itself.
  Is another lab still running in a second terminal? Close it first."""


def plain_error(kind, error, trace) -> None:
    """Python calls this when a program stops on an error. Any other error is shown in full, as usual."""
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if issubclass(kind, TypeError) and not key and "authentication" in str(error):
        print(NO_KEY, file=sys.stderr)
    elif issubclass(kind, AuthenticationError):
        print(NO_KEY if "REPLACE_ME" in key else BAD_KEY, file=sys.stderr)    # .env.example, copied but not filled in
    elif issubclass(kind, APIConnectionError):
        print(NO_NETWORK, error.__cause__ or error, file=sys.stderr)          # the cause never contains the key
    else:
        sys.__excepthook__(kind, error, trace)


sys.excepthook = plain_error
