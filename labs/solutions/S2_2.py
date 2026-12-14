"""Solution of lab 2.2: check every model answer against the schema before it is written; repair once, else review."""

import json

from assist_fixes import apply
from common import commit, finish, put, reference, sh, workspace

repo = workspace("2.2")


def numbers() -> dict:
    output = sh("uv run python tools/measure.py 2.2 --json", repo)
    return json.loads(output.split("RESULT ", 1)[1].splitlines()[0])


before = numbers()
assert before["invalid"] == 9 and before["review"] == 0 and before["unversioned"] == 120, before
print("before:", before)
apply(repo, "2.2")
put(repo, "tests/assist/test_schema.py", reference("2.2-test_schema.py"))
after = numbers()
assert after["invalid"] == 0 and after["review"] == 2 and after["drafts"] == 118 and after["calls"] == 129, after
print("after: ", after)
commit(repo, "Booking assistant: validate model output before writing; one repair, then the review queue")
finish(repo, "2.2")
