"""ENGINE ROOM: turns "no internet" into one short message, instead of forty lines of error. Any other error still
shows in full. A program switches it on with:   import plain_errors
"""
import sys

import httpx

NO_INTERNET = """
STOP: the web service couldn't be reached.
  Check your internet. On a work laptop, try your phone's hotspot. Then run it again.
  Still stuck? Post this line in the group:"""


def plain_error(kind, error, trace) -> None:
    """Python calls this when a program stops on an error."""
    if issubclass(kind, httpx.HTTPError):
        print(NO_INTERNET, f"{kind.__name__}: {error}", file=sys.stderr)
    else:
        sys.__excepthook__(kind, error, trace)


sys.excepthook = plain_error
