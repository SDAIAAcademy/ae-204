"""Solution of lab 4.2: reproduce the ticket with a test, bisect to the commit, then read the agent's diagnosis."""

from common import commit, edit, features, finish, put, reference, sanad, sh, workspace

repo = workspace("4.2")
assert "77 passed" in sh("uv run pytest", repo), "every existing test passes: none covers half hours"

put(repo, "tests/test_regression_0412.py", reference("4.2-test_regression_0412.py"))
assert "assert 9000 == 13500" in sh("uv run pytest tests/test_regression_0412.py", repo, fails=True)

sh("git bisect start HEAD v1.4.0", repo)
log = sh("git bisect run uv run pytest tests/test_regression_0412.py", repo)
first_bad = sh("git rev-parse --short refs/bisect/bad", repo)
subject = sh("git log -1 --format=%s refs/bisect/bad", repo)
sh("git bisect reset", repo)
assert "is the first bad commit" in log
assert subject == "Refactor quote: name the hours of the booking", subject
print(f"bisect: {first_bad} {subject} ({log.count('running')} test runs over 11 commits)")

# Only now the agent. It blames the newest commit on the file and runs no test.
said = sanad(repo, "4.2", "4.2")
suspect = sh('git log -1 --format=%h --grep="Split the peak"', repo)
assert suspect in said and "(4 tool calls" in said and "pytest" not in said.split("TASK")[1]

edit(repo, features.REGRESSION_FIX)
assert "78 passed" in sh("uv run pytest", repo)
put(repo, "notes/4.2-diagnosis.md", reference("4.2-diagnosis.md").replace("FIRST_BAD", first_bad).replace("SUSPECT", suspect))
commit(repo, "Charge half hours again (ticket 0412)")
finish(repo, "4.2")
