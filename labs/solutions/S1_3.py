"""Solution of lab 1.3: the product owner's request as a specification with five acceptance criteria."""

from common import KIT, commit, finish, put, sh, workspace

repo = workspace("1.3")
assert "quickly and easily" in (repo / "requests/reschedule.md").read_text(encoding="utf-8")

# A first draft that only repeats the request fails the check: nothing in it can be verified.
put(repo, "specs/reschedule.md", "# Move a booking\n\n### AC1: moving\nCustomers can move a booking quickly and easily.\n")
draft = sh("uv run ../lab.py check 1.3", repo, fails=True)
assert "write it as Given / When / Then" in draft and "'quickly' cannot be checked" in draft

# The reference specification is the one the later labs are built on.
put(repo, "specs/reschedule.md", (KIT / "overlay/spec-reschedule/specs/reschedule.md").read_text(encoding="utf-8"))
commit(repo, "Specify moving a booking")
finish(repo, "1.3")
