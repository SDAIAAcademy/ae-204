"""Solution of lab 3.2: the nightly re-check in batches, paced under the limit, over one kept-alive connection."""

import json

from assist_fixes import apply
from common import commit, finish, sh, workspace

repo = workspace("3.2")


def numbers() -> dict:
    output = sh("uv run python tools/measure.py 3.2 --json", repo)
    return json.loads(output.split("RESULT ", 1)[1].splitlines()[0])


before = numbers()
assert before["calls"] == 100 and before["refused"] >= 5 and before["connections"] == 100, before
print("before:", before)
apply(repo, "3.2")
after = numbers()
assert after["calls"] == 2 and after["refused"] == 0 and after["failed"] == 0 and after["connections"] == 1, after
print("after: ", after)
commit(repo, "Re-check: batches of 50, paced, one kept-alive connection")
finish(repo, "3.2")
