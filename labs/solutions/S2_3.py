"""Solution of lab 2.3: take the caller's deadline, pass what is left down to the model, write nothing late."""

import json

from assist_fixes import apply
from common import commit, finish, sh, workspace

repo = workspace("2.3")


def numbers() -> dict:
    output = sh("uv run python tools/measure.py 2.3 --json", repo)
    return json.loads(output.split("RESULT ", 1)[1].splitlines()[0])


before = numbers()
assert before["orphans"] >= 4 and before["after_ms"] >= 2000 and before["stopped"] == 0, before
print("before:", before)
apply(repo, "2.3")
after = numbers()
assert after["orphans"] <= 1 and after["after_ms"] <= 300 and after["stopped"] >= 1, after
print("after: ", after)
commit(repo, "Booking assistant: honour X-Deadline-Ms and pass the time left to the model")
finish(repo, "2.3")
