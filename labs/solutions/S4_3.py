"""Solution of lab 4.3: a pull request description and a change note for the reschedule feature."""

from common import commit, finish, put, reference, sh, workspace

repo = workspace("4.3")
# The facts the description states are read from the branch, not remembered.
assert "89 passed" in sh("uv run pytest", repo)
assert sh("uv run ruff check .", repo) == "All checks passed!"
assert "no issues found" in sh("uv run mypy", repo)
stat = sh("git diff --shortstat v1.4.0 -- src tests", repo)
assert "9 files changed" in stat, stat
print("the change:", stat)

put(repo, "docs/pr-reschedule.md", reference("4.3-pr-reschedule.md"))
put(repo, "CHANGELOG.md", reference("4.3-CHANGELOG.md"))
commit(repo, "Describe the reschedule pull request and add the change note")
finish(repo, "4.3")
