"""Solution of lab 4.1: a pipeline that passes, fails on the seeded vulnerable change, and passes after the fix."""

from common import commit, finish, put, reference, sh, workspace

repo = workspace("4.1")
put(repo, ".github/workflows/ci.yml", reference("4.1-ci.yml"))
commit(repo, "Add the CI pipeline")

first = sh("uv run ../ci_local.py", repo)
assert "pipeline passed" in first and first.count("  ok   ") == 6
print(first)

sh('git merge -q --no-edit seeded/4.1', repo)
second = sh("uv run ../ci_local.py", repo, fails=True)
assert "FAIL Security scan" in second and "pipeline FAILED" in second
assert "ok   Tests" in second, "the tests pass on the vulnerable change: only the scan stops it"
assert "Dependency audit" not in second, "the job stopped at the first failing step"
print(second)

sh('git merge -q --no-edit fix/4.1', repo)
third = sh("uv run ../ci_local.py", repo)
assert "pipeline passed" in third
print(third.splitlines()[-1])
finish(repo, "4.1")
