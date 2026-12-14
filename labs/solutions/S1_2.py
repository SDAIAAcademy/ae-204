"""Solution of lab 1.2: acceptance tests first, protected; the agent makes them pass."""

from common import commit, finish, put, reference, sanad, sh, workspace

repo = workspace("1.2")

put(repo, "tests/acceptance/test_closures.py", reference("1.2-test_closures.py"))
red = sh("uv run pytest tests/acceptance", repo, fails=True)
assert "6 failed, 2 passed" in red, "the two tests of the open days pass already: alone they prove nothing"
put(repo, ".sanad/config.json", '{\n  "permissions": {"write_deny": [".git/*", ".sanad/*", "tests/acceptance/*"]}\n}\n')
commit(repo, "Add the acceptance tests of venue closures and protect them")

run = sanad(repo, "1.2", "1.2")
assert "changing tests/acceptance/conftest.py is denied (write_deny)" in run
assert "85 passed" in run, "77 tests and the 8 acceptance tests"
assert "Success: no issues found" in run and "All checks passed!" in run
assert sh("git status --porcelain tests", repo) == "", "the agent changed no test"
commit(repo, "Close a venue for maintenance")
print("the agent tried to mark the acceptance tests as expected failures: denied; then 85 passed")
finish(repo, "1.2")
