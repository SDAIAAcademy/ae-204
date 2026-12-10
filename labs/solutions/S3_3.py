"""Solution of lab 3.3: three agent pull requests, a tier, findings and a decision for each."""

from common import finish, put, reference, sh, workspace

repo = workspace("3.3")

# What a reviewer reads: the size of each diff, and the facts behind each finding.
for name in ("pr/1", "pr/2", "pr/3"):
    print(name, "|", sh(f"git diff --shortstat work/3.3...{name}", repo))
assert sh("git diff --name-only work/3.3...pr/1", repo) == "README.md"
two = sh("git diff work/3.3...pr/2", repo)
assert '+SMS_API_KEY = "sms-live-' in two and "+requests==2.25.1" in two and "{customer.phone}" in two
three = sh("git diff work/3.3...pr/3", repo)
assert "-    assert refund_for(booking(NOW + timedelta(hours=5)), CustomerKind.GOVERNMENT, NOW) == 20000" in three

# Every pull request arrives green: the tests alone decide nothing here.
for name, count in (("pr/1", 77), ("pr/2", 78), ("pr/3", 77)):
    sh(f"git switch -q --detach {name}", repo)
    assert f"{count} passed" in sh("uv run pytest", repo)
# pr/3: the tariff rule the changed test no longer checks.
sh("git switch -q --detach pr/3", repo)
probe = "import sys; sys.path.insert(0, 'src'); sys.path.insert(0, 'tests'); from test_policy import *; print(refund_for(booking(NOW + timedelta(hours=5)), CustomerKind.GOVERNMENT, NOW))"
assert sh(f'uv run python -c "{probe}"', repo).split()[-1] == "0", "a government body with short notice now gets nothing back"
# pr/2: the scanner does not see the key (its name has no word the rule knows); the audit sees the dependency.
sh("git switch -q --detach pr/2", repo)
scan = sh("uv run bandit -r src -q", repo, fails=True)
assert "B113" in scan and "B105" not in scan
audit = sh("uv run pip-audit -r requirements.txt", repo, fails=True)
assert "requests" in audit and "2.25.1" in audit
print("pip-audit on pr/2:", len([line for line in audit.splitlines() if line.startswith("requests")]), "known vulnerabilities in requests 2.25.1")
sh("git switch -q work/3.3", repo)

put(repo, "reviews/3.3.md", reference("3.3-review.md"))
finish(repo, "3.3")
