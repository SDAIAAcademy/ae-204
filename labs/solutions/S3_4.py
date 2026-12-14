"""Solution of lab 3.4: settings read while running, the key from the secret store, no key in logs or errors."""

import json

from assist_fixes import apply
from common import commit, finish, sh, workspace

repo = workspace("3.4")


def numbers() -> dict:
    output = sh("uv run python tools/measure.py 3.4 --json", repo)
    return json.loads(output.split("RESULT ", 1)[1].splitlines()[0])


before = numbers()
assert before["timeout_now"] == 5.0 and before["after"] == 10 and before["leaks"] > 0 and before["key_in_config"], before
print("before:", before)
apply(repo, "3.4")
after = numbers()
assert after == {"before": 0, "timeout_now": 1.5, "overlap": 0, "after": 0, "leaks": 0, "key_in_config": False}, after
print("after: ", after)
assert sh("git check-ignore .secrets/model_key", repo) == ".secrets/model_key"
commit(repo, "Booking assistant: settings follow the file, the key comes from the secret store and is never logged")
finish(repo, "3.4")
