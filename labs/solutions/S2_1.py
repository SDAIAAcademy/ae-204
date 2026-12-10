"""Solution of lab 2.1: the same task without and with a context file of under 100 lines."""

from common import KIT, commit, finish, put, sanad, workspace

repo = workspace("2.1")

before = sanad(repo, "2.1", "2.1-before")
assert "python setup.py test" in before, "without a context file the agent follows the stale README"
assert "(5 tool calls" in before

context = (KIT / "overlay/agents/AGENTS.md").read_text(encoding="utf-8")
assert len(context.splitlines()) < 100
put(repo, "AGENTS.md", context)
commit(repo, "Add AGENTS.md for coding agents")

after = sanad(repo, "2.1", "2.1-after")
assert "(1 tool calls" in after and "77 passed" in after
print(f"tool calls: 5 without AGENTS.md, 1 with it ({len(context.splitlines())} lines)")
finish(repo, "2.1")
