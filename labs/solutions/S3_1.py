"""Solution of lab 3.1: a durable queue in SQLite, with idempotency keys and a dead-letter state."""

import json

from assist_fixes import apply
from common import commit, finish, sh, workspace

repo = workspace("3.1")


def numbers() -> dict:
    output = sh("uv run python tools/measure.py 3.1 --json", repo)
    return json.loads(output.split("RESULT ", 1)[1].splitlines()[0])


before = numbers()
assert before["lost"] == 25 and before["duplicates"] == 3, before
print("before:", before)
apply(repo, "3.1")
after = numbers()
assert after == {"duplicates": 0, "accepted": 26, "completed": 25, "lost": 0, "dead": 1}, after
print("after: ", after)
commit(repo, "Booking assistant: keep jobs in SQLite, honour Idempotency-Key, dead-letter what cannot succeed")
finish(repo, "3.1")
