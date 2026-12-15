"""Solution of lab 1.4: scan the change and the dependencies, fix the vulnerability, the secret and the pin."""

import re

from common import commit, edit, features, finish, put, reference, sh, workspace

repo = workspace("1.4")
assert "79 passed" in sh("uv run pytest", repo), "the vulnerable change arrives with green tests"

scan = sh("uv run bandit -r src -q", repo, fails=True)
found = re.findall(r"Issue: \[(B\d+):", scan)
assert sorted(found) == ["B105", "B404", "B602"], found
print("bandit:", ", ".join(sorted(found)), "| B602 is the shell with a label a caller sends; B105 the token")

audit = sh("uv run pip-audit -r requirements.txt", repo, fails=True)
advisories = sorted(set(re.findall(r"jinja2\s+3\.1\.2\s+(\S+)\s+(\S+)", audit)))
assert advisories and max(fix for _, fix in advisories) == "3.1.6", audit
print(f"pip-audit: jinja2 3.1.2 has {len(advisories)} known vulnerabilities; the last is fixed in 3.1.6")

licences = sh("uv run --with pip-licenses pip-licenses --packages Jinja2 MarkupSafe", repo)
rows = [line.split() for line in licences.splitlines() if line.split()[:1] in (["Jinja2"], ["MarkupSafe"])]
assert len(rows) == 2 and all("BSD" in " ".join(row[2:]) for row in rows), licences
print("pip-licenses: Jinja2 and MarkupSafe are under BSD licences")

edit(repo, features.ARCHIVE_FIX)
edit(repo, features.JINJA_FIX)
edit(repo, features.JINJA_LOCK)  # what `uv lock` writes; kept as edits so the solution needs no network
sh("uv lock --check", repo)  # the edited lock file is what uv would write
sh("uv run bandit -r src -q", repo)  # exit code 0: nothing to report
assert "No known vulnerabilities found" in sh("uv run pip-audit -r requirements.txt", repo)
assert "79 passed" in sh("uv run pytest", repo)
put(repo, "notes/1.4-findings.md", reference("1.4-findings.md"))
commit(repo, "Archive without a shell or a token in the code; update Jinja2")
finish(repo, "1.4")
