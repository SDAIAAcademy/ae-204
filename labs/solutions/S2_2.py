"""Solution of lab 2.2: a skill for adding an endpoint, and a hook that lints after each edit."""

from common import commit, finish, put, reference, sanad, sh, workspace

repo = workspace("2.2")

# Without the skill and the hook: the route arrives with an unused import and no test.
bare = sanad(repo, "2.2", "2.2-bare")
assert "(6 tool calls, 0 denied, 0 hook runs)" in bare
assert "F401" in sh("uv run ruff check .", repo, fails=True)
assert "customer_bookings" not in (repo / "tests/test_api.py").read_text(encoding="utf-8")
sh("git reset -q --hard", repo)

put(repo, ".agents/skills/add-endpoint/SKILL.md", reference("2.2-SKILL.md"))
put(repo, ".sanad/config.json", '{\n  "hooks": {"after_edit": ["uv run ruff check {path}"]}\n}\n')
commit(repo, "Add the add-endpoint skill and a lint hook")

run = sanad(repo, "2.2", "2.2")
assert "load_skill" in run and "F401" in run
assert "hook runs)" in run and "0 hook runs" not in run
assert "17 passed" in run, "fifteen API tests and the two new ones"
commit(repo, "Add GET /customers/<id>/bookings")
finish(repo, "2.2")
