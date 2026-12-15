"""Solution of lab 4.3: shadow the new extractor behind the facade, compare, move one slice."""

import json

from assist_fixes import apply
from common import commit, finish, put, reference, sh, workspace

repo = workspace("4.3")


def numbers() -> dict:
    output = sh("uv run python tools/measure.py 4.3 --json", repo)
    return json.loads(output.split("RESULT ", 1)[1].splitlines()[0])


before = numbers()
assert before["comparisons"] == 0, before
apply(repo, "4.3")
after = numbers()
assert after["comparisons"] == 120 and after["complete"] == 120, after
print("agreement, all six fields:", {lang: round(100 * a["all six"]) for lang, a in after["agreement"].items()})
assert round(100 * after["agreement"]["en"]["all six"]) == 91 and after["agreement"]["ar"]["all six"] == 0
put(repo, "notes/4.3-migration.md", reference("4.3-migration.md"))
commit(repo, "Facade: shadow the model path, keep comparisons, move 10% of English requests")
finish(repo, "4.3")
