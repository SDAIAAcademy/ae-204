"""Solution of lab 4.4: the team's agent-use rules and the capstone choice."""

import re

from common import commit, finish, put, reference, workspace

repo = workspace("4.4")
incidents = (repo / "docs/incidents.md").read_text(encoding="utf-8")
rules = reference("4.4-agent-rules.md")
answered = set("".join(re.findall(r"\(Incidents? ([\d and]+)\)", rules)))
assert incidents.count("An agent") >= 3 and set("12345") <= answered, "every incident is answered by a rule"
put(repo, "docs/agent-rules.md", rules)
put(repo, "notes/capstone-choice.md", reference("4.4-capstone-choice.md"))
commit(repo, "Add the team's rules for agent use")
finish(repo, "4.4")
