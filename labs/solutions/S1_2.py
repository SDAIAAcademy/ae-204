"""Solution of lab 1.2: trace POST /bookings by hand and fix the cause of the failing test."""

from common import commit, edit, features, finish, put, reference, sh, workspace

repo = workspace("1.2")
failing = sh("uv run pytest", repo, fails=True)
assert "1 failed, 77 passed" in failing and "test_back_to_back_booking_is_accepted" in failing
assert "assert 409 == 201" in failing, "the request is refused as a conflict"

put(repo, "notes/1.2-trace.md", reference("1.2-trace.md"))
edit(repo, features.OVERLAP_FIX)
assert "79 passed" in sh("uv run pytest", repo)
commit(repo, "Fix back-to-back bookings: slots are half-open")
finish(repo, "1.2")
