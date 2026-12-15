"""Solution of lab 2.4: one layer retries, with exponential backoff, jitter and a retry budget."""

import json

from assist_fixes import apply
from common import commit, finish, sh, workspace

repo = workspace("2.4")


def numbers() -> dict:
    output = sh("uv run python tools/measure.py 2.4 --json", repo)
    return json.loads(output.split("RESULT ", 1)[1].splitlines()[0])


before = numbers()
assert before["outage_calls"] == 1280 and before["rejected_calls"] == 640 and before["burst"] == 100, before
print("before:", before)
apply(repo, "2.4")
after = numbers()
assert after["outage_calls"] <= 40 and after["rejected_calls"] == 10 and after["partial_ok"] >= 190 and after["burst"] <= 40, after
print("after: ", after)
commit(repo, "Booking assistant: retry in one layer only, with backoff, jitter and a budget")
finish(repo, "2.4")
