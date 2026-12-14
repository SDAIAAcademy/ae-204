"""Solution of lab 3.3: cache answers by normalised input, model and prompt version; stream through the gateway."""

import json

from assist_fixes import apply
from common import commit, finish, sh, workspace

repo = workspace("3.3")


def numbers() -> dict:
    output = sh("uv run python tools/measure.py 3.3 --json", repo)
    return json.loads(output.split("RESULT ", 1)[1].splitlines()[0])


before = numbers()
assert before["calls"] == 120 and before["hits"] == 0 and before["via_first_ms"] >= 500, before
print("before:", before)
apply(repo, "3.3")
after = numbers()
assert after["calls"] == 92 and after["hits"] == 28 and after["stale"] == 0 and after["via_first_ms"] <= 300, after
print("after: ", after)
commit(repo, "Booking assistant: cache by normalised text, model and prompt version; no buffering on the stream route")
finish(repo, "3.3")
