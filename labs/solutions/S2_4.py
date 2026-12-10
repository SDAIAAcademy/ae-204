"""Solution of lab 2.4: two plan steps by the agent, each reviewed and committed before the next."""

from common import commit, edit, features, finish, sanad, sh, workspace

repo = workspace("2.4")

one = sanad(repo, "2.4-step1", "2.4-step1")
assert "4 passed" in one, "the check of step 1"
changed = sh("git status --porcelain", repo)
assert sorted(line.split()[-1] for line in changed.splitlines()) == ["src/hajz/policy.py", "tests/test_policy.py"]
commit(repo, "Add the reschedule rule (plan step 1)")

two = sanad(repo, "2.4-step2", "2.4-step2")
assert "5 passed" in two and "86 passed" in two, "the check of step 2 and the whole suite"
# Review of the diff: one hunk is not in the plan. The tests did not catch it.
diff = sh("git diff src/hajz/service.py", repo)
assert '-            raise PolicyError("a booking that has started cannot be cancelled", code="started")' in diff
edit(repo, [(path, new, old) for path, old, new in features.RESCHEDULE_OVERREACH])  # reject that hunk
assert "86 passed" in sh("uv run pytest", repo)
commit(repo, "Move a booking in the service (plan step 2)")
print("step 2: the agent removed the 'started' check of cancel; 86 tests passed with and without it")
finish(repo, "2.4")
