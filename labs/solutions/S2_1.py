"""Solution of lab 2.1: an HTTP contract the callers can rely on: status codes, request ids, versions."""

from assist_fixes import apply
from common import commit, finish, put, reference, sh, workspace

repo = workspace("2.1")
before = sh("uv run python tools/measure.py 2.1", repo)
assert "0 of 8 contract cases pass" in before, before
print("before:", before.splitlines()[-1])
apply(repo, "2.1")
put(repo, "tests/assist/test_service.py", reference("2.1-test_service.py"))
after = sh("uv run python tools/measure.py 2.1", repo)
assert "8 of 8 contract cases pass" in after, after
print("after: ", after.splitlines()[-1])
commit(repo, "Booking assistant: status codes callers can act on, request ids and versions in every answer")
finish(repo, "2.1")
